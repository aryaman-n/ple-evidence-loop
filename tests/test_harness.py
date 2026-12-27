"""Offline regression tests; no model calls, network, Docker or benchmark data."""
import asyncio
import dataclasses
import json
import sys
import time
import types
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import engine
import serve


PASS = json.dumps({"status": "PASS", "checks": [{
    "requirement": "requested report", "result": "pass",
    "evidence": "/app/out/report.md reopened; required values and units present",
}], "issues": []})
FAIL = json.dumps({"status": "FAIL", "checks": [], "issues": ["Fix missing units"]})


class Session:
    instruction = "Produce /app/out/report.md with checked engineering calculations."
    workdir = "/app"
    limits = {"exec_timeout_sec": 600}
    mcp_servers = []

    def __init__(self):
        self.final_message = "original"
        self.log = AsyncMock()
        self.usage = AsyncMock()
        self.read_file = AsyncMock(return_value=b"test")
        self.write_file = AsyncMock()

    def time_left(self):
        return 3600


def agent(role="work", settings=None):
    settings = settings or serve.Settings()
    session = serve.PhaseSession(Session(), "instruction", 3600)
    budget = serve.Budget(settings)
    return serve.PhaseAgent(session, budget, role, settings,
                            settings.max_calls, settings.max_output_tokens)


class BudgetTests(unittest.TestCase):
    def test_output_reservation_refunds_only_observed_usage(self):
        budget = serve.Budget(serve.Settings(max_output_tokens=5000))
        amount = budget.reserve(3000)
        budget.settle(amount, types.SimpleNamespace(completion_tokens=700, prompt_tokens=500))
        self.assertEqual(budget.output_charged, 700)
        self.assertEqual(budget.input_observed, 500)
        amount = budget.reserve(3000)
        budget.settle(amount, None)
        self.assertEqual(budget.output_charged, 3700)
        self.assertEqual(budget.unmetered_calls, 1)
        self.assertEqual(budget.reserve(3000), 1300)
        with self.assertRaises(serve.BudgetStop):
            budget.reserve(3000)

    def test_attempt_limit_cannot_be_refunded(self):
        budget = serve.Budget(serve.Settings(max_calls=1))
        amount = budget.reserve(1024)
        budget.settle(amount, types.SimpleNamespace(completion_tokens=0, prompt_tokens=0))
        with self.assertRaises(serve.BudgetStop):
            budget.reserve(1024)

    def test_reported_input_limit_stops_next_request(self):
        budget = serve.Budget(serve.Settings(max_input_tokens=100))
        amount = budget.reserve(1024)
        budget.settle(amount, types.SimpleNamespace(completion_tokens=10, prompt_tokens=101))
        with self.assertRaises(serve.BudgetStop):
            budget.reserve(1024)


class VerdictTests(unittest.TestCase):
    def test_evidenced_pass_requires_actual_inspection(self):
        self.assertTrue(serve.review_passed(PASS, 1))
        self.assertFalse(serve.review_passed(PASS, 0))

    def test_empty_partial_and_ambiguous_verdicts_fail_closed(self):
        for text in ("", "PASS", "{}", "[]", "null", FAIL, PASS[:-1]):
            with self.subTest(text=text):
                self.assertFalse(serve.review_passed(text, 1))

    def test_evidence_and_coverage_required(self):
        parsed = json.loads(PASS)
        parsed["checks"][0]["evidence"] = " "
        self.assertFalse(serve.review_passed(json.dumps(parsed), 1))
        parsed["checks"] = []
        self.assertFalse(serve.review_passed(json.dumps(parsed), 1))
        parsed["checks"] = [{"requirement": "x", "evidence": "not relevant", "result": "not_applicable"}]
        self.assertFalse(serve.review_passed(json.dumps(parsed), 1))


class RuntimeTests(unittest.IsolatedAsyncioTestCase):
    async def test_image_tool_reserves_slot_before_mcp_catalog_selection(self):
        worker = agent()
        worker.session.parent.mcp_servers = [{"name": "apps", "url": "http://test/mcp"}]
        class Server:
            def __init__(self, session, spec):
                self.name = "apps"
                self.tools = [{"name": f"t{i}", "inputSchema": {"type": "object"}}
                              for i in range(engine.MAX_TOOLS - len(engine.TOOLS))]
            async def start(self):
                return None
        with patch.object(engine, "MCPServer", Server):
            await worker.connect_mcp()
        names = [t["function"]["name"] for t in worker.tools]
        self.assertLessEqual(len(names), engine.MAX_TOOLS)
        self.assertIn("view_image", names)
        self.assertIn("mcp_find", names)
        self.assertIn("mcp_call", names)

    async def test_phase_session_isolates_final_and_suppresses_logs(self):
        parent = Session()
        phase = serve.PhaseSession(parent, "different instruction", 12)
        phase.final_message = "review verdict"
        await phase.log("private task data")
        parent.log.assert_not_called()
        self.assertEqual(parent.final_message, "original")
        self.assertLessEqual(phase.time_left(), 12)
        self.assertEqual(phase.workdir, "/app")

    async def test_verifier_blocks_direct_write_and_unannotated_mcp(self):
        reviewer = agent("verify")
        for name, args in (("write_file", {}), ("edit_file", {}),
                           ("mcp_call", {"tool": "save_document"}),
                           ("save_document", {})):
            result = await reviewer.run_tool(name, args)
            self.assertTrue(result.startswith("error:"))
        reviewer.session.parent.write_file.assert_not_called()

    async def test_stream_failures_consume_output_reservation(self):
        worker = agent(settings=serve.Settings(max_calls=1))
        with patch.object(engine.Agent, "stream", new=AsyncMock(side_effect=engine.StreamCut("cut"))):
            with self.assertRaises(engine.StreamCut):
                await worker.stream([], "auto", 0)
            with self.assertRaises(serve.BudgetStop):
                await worker.stream([], "auto", 0)
        self.assertEqual(worker.budget.calls, 1)
        self.assertEqual(worker.budget.unmetered_calls, 1)
        self.assertGreater(worker.budget.output_charged, 0)

    async def test_retry_attempts_use_same_governor(self):
        worker = agent(settings=serve.Settings(max_calls=2))
        with patch.object(engine.Agent, "stream", new=AsyncMock(side_effect=engine.StreamCut("cut"))), \
             patch.object(engine, "RETRY_WAITS", (0, 0, 0)):
            with self.assertRaises(serve.BudgetStop):
                await worker.complete()
        self.assertEqual(worker.budget.calls, 2)

    async def test_image_is_delivered_after_tool_result_as_multimodal_content(self):
        worker = agent()
        worker.session.parent.read_file.return_value = b"\x89PNG\r\n\x1a\ncontent"
        result = await worker.run_tool("view_image", {"path": "drawing.png"})
        self.assertNotIn("base64", result)
        worker.messages = [{"role": "tool", "tool_call_id": "image-call", "content": result}]
        with patch.object(engine.Agent, "complete", new=AsyncMock(return_value=engine.Reply())):
            await worker.complete()
            self.assertEqual(worker.messages[0]["role"], "tool")
            self.assertEqual(worker.messages[1]["content"][1]["type"], "image_url")
            image_message = worker.messages[1]
            await worker.complete()
            self.assertIsInstance(image_message["content"], str)
        self.assertEqual(worker.observations, 1)

    async def test_invalid_and_oversize_image_return_explicit_error(self):
        worker = agent()
        for data in (b"not png", b"\xff\xd8\xff" + b"x" * (2 * 1024 * 1024)):
            worker.session.parent.read_file.return_value = data
            result = await worker.run_tool("view_image", {"path": "image.bin"})
            self.assertTrue(result.startswith("error:"))
        self.assertEqual(worker.pending_images, [])

    async def test_mcp_verifier_keeps_only_declared_read_only_tools(self):
        reviewer = agent("verify")
        async def connect(current):
            current.mcp = {
                "read": (None, {"annotations": {"readOnlyHint": True}}),
                "write": (None, {"annotations": {"readOnlyHint": False}}),
                "unknown": (None, {}),
            }
            current.tools += [engine.tool(n, n, []) for n in current.mcp]
            return "catalog"
        with patch.object(engine.Agent, "connect_mcp", connect):
            await reviewer.connect_mcp()
        self.assertEqual(set(reviewer.mcp), {"read"})
        names = {t["function"]["name"] for t in reviewer.tools}
        self.assertNotIn("write_file", names)
        self.assertNotIn("write", names)
        self.assertIn("view_image", names)

    async def test_repair_and_recheck_preserve_manifest(self):
        parent = Session()
        seen = []
        results = iter(["initial manifest", FAIL, "repaired manifest", PASS])
        async def run(current):
            seen.append((current.role, current.session.instruction))
            current.observations = 1
            return next(results)
        with patch.object(serve.PhaseAgent, "run", run), \
             patch.object(serve.Settings, "from_env", return_value=serve.Settings()):
            final = await serve.solve(parent)
        self.assertEqual([r for r, _ in seen], ["work", "verify", "repair", "verify"])
        self.assertTrue(final.startswith("repaired manifest"))
        self.assertTrue(final.endswith("verification: passed."))
        self.assertNotIn(FAIL, seen[-1][1])
        self.assertNotIn(PASS, parent.final_message)

    async def test_blank_verifier_never_produces_pass(self):
        parent = Session()
        async def run(current):
            current.observations = 1
            return "manifest" if current.role == "work" else ""
        settings = serve.Settings(max_fix_rounds=0)
        with patch.object(serve.PhaseAgent, "run", run), \
             patch.object(serve.Settings, "from_env", return_value=settings):
            final = await serve.solve(parent)
        self.assertIn("incomplete or defects remain", final)

    async def test_verification_ablation_runs_one_phase(self):
        parent = Session()
        roles = []
        async def run(current):
            roles.append(current.role)
            return "manifest"
        with patch.object(serve.PhaseAgent, "run", run), \
             patch.object(serve.Settings, "from_env", return_value=serve.Settings(verify=False)):
            final = await serve.solve(parent)
        self.assertEqual(roles, ["work"])
        self.assertTrue(final.endswith("verification: disabled."))


if __name__ == "__main__":
    unittest.main()
