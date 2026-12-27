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
from openai import _base_client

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


class AllocationTests(unittest.IsolatedAsyncioTestCase):
    async def run_to_phase_limits(self, max_calls, max_fix_rounds=1):
        """Consume real shared reservations while replacing model work with results."""
        settings = serve.Settings(max_calls=max_calls, max_fix_rounds=max_fix_rounds)
        parent = Session()
        phases = []
        reviews = 0
        shared = None

        async def run(current):
            nonlocal reviews, shared
            shared = current.budget
            allowance = current.call_ceiling - shared.calls
            phases.append({"role": current.role, "calls": allowance,
                           "outputs": current.output_ceiling_total - shared.output_charged,
                           "remaining_outputs": settings.max_output_tokens - shared.output_charged})
            for _ in range(allowance):
                reserved = shared.reserve(engine.MIN_OUTPUT)
                shared.settle(reserved, types.SimpleNamespace(completion_tokens=15, prompt_tokens=40))
            if current.role == "verify":
                reviews += 1
                current.observations = 1 if allowance >= 2 else 0
                return FAIL if reviews == 1 else PASS
            return "repaired manifest" if current.role == "repair" else "initial manifest"

        with patch.object(serve.PhaseAgent, "run", run), \
             patch.object(serve.Settings, "from_env", return_value=settings):
            final = await serve.solve(parent)
        self.assertLessEqual(shared.calls, max_calls)
        return final, parent, phases, shared

    async def test_24_call_boundary_preserves_inspection_and_verdict_after_repair(self):
        final, parent, phases, budget = await self.run_to_phase_limits(24)
        self.assertEqual([(p["role"], p["calls"]) for p in phases],
                         [("work", 15), ("verify", 4), ("repair", 2), ("verify", 3)])
        self.assertEqual(budget.calls, 24)
        self.assertEqual(phases[-1]["outputs"], phases[-1]["remaining_outputs"])
        self.assertTrue(final.startswith("repaired manifest"))
        self.assertTrue(final.endswith("verification: passed."))
        self.assertEqual(parent.final_message, "repaired manifest")
        with self.assertRaises(serve.BudgetStop):
            budget.reserve(engine.MIN_OUTPUT)

    async def test_minimum_repair_chain_leaves_two_requests_for_final_review(self):
        final, _, phases, budget = await self.run_to_phase_limits(13)
        self.assertEqual([(p["role"], p["calls"]) for p in phases],
                         [("work", 8), ("verify", 2), ("repair", 1), ("verify", 2)])
        self.assertEqual(budget.calls, 13)
        self.assertTrue(final.endswith("verification: passed."))

    async def test_short_budgets_skip_repair_without_recheck_capacity(self):
        for limit, expected in ((6, [("work", 3), ("verify", 3)]),
                                (4, [("work", 2), ("verify", 2)]),
                                (2, [("work", 1)])):
            with self.subTest(limit=limit):
                final, parent, phases, _ = await self.run_to_phase_limits(limit)
                self.assertEqual([(p["role"], p["calls"]) for p in phases], expected)
                self.assertTrue(final.startswith("initial manifest"))
                self.assertNotIn("verification: passed", final)
                self.assertEqual(parent.final_message, "initial manifest")
                self.assertTrue(all(p["calls"] >= 2 for p in phases if p["role"] == "verify"))

    async def test_review_without_repairs_receives_all_remaining_requests(self):
        final, _, phases, budget = await self.run_to_phase_limits(24, max_fix_rounds=0)
        self.assertEqual([(p["role"], p["calls"]) for p in phases],
                         [("work", 15), ("verify", 9)])
        self.assertEqual(budget.calls, 24)
        self.assertEqual(phases[-1]["outputs"], phases[-1]["remaining_outputs"])
        self.assertTrue(final.endswith("verification: incomplete or defects remain."))


class RuntimeTests(unittest.IsolatedAsyncioTestCase):
    @staticmethod
    def api_failure(code):
        secret = "SENSITIVE_KEY_AND_PRIVATE_TASK_SENTINEL"
        http = _base_client.httpx2
        response = http.Response(
            400, headers={"x-private": secret},
            request=http.Request("POST", "https://example.invalid",
                                 headers={"Authorization": "Bearer " + secret}),
        )
        return engine.openai.BadRequestError(
            secret, response=response,
            body={"message": secret, "code": code, "param": secret,
                  "type": secret, "failed_generation": secret},
        )

    async def test_known_tool_failure_logs_only_safe_classification(self):
        worker = agent()
        error = self.api_failure("tool_use_failed")
        with patch.object(engine.Agent, "run", new=AsyncMock(side_effect=error)):
            result = await worker.run()
        self.assertEqual(worker.stop_reason, "model API failure")
        logged = worker.session.parent.log.call_args.args[0]
        self.assertEqual(json.loads(logged), {"event": "model_api_error",
                         "exception_class": "BadRequestError", "http_status": 400,
                         "error_code": "tool_use_failed"})
        self.assertNotIn("SENSITIVE_KEY", logged + result)
        self.assertNotIn("failed_generation", logged)

    async def test_unknown_error_metadata_is_not_disclosed(self):
        worker = agent()
        error = self.api_failure("SENSITIVE_UNKNOWN_ERROR_CODE")
        with patch.object(engine.Agent, "run", new=AsyncMock(side_effect=error)):
            result = await worker.run()
        logged = worker.session.parent.log.call_args.args[0]
        self.assertEqual(json.loads(logged)["error_code"], "unclassified")
        self.assertNotIn("SENSITIVE", logged + result)
        # Unknown subclass names and noninteger status values are not trusted
        # metadata either, even if supplied by a provider wrapper.
        error_type = type("SENSITIVE_CUSTOM_CLASS", (engine.openai.OpenAIError,), {})
        unknown = error_type("SENSITIVE_MESSAGE")
        unknown.status_code = "SENSITIVE_STATUS"
        unknown.code = "SENSITIVE_CODE"
        safe = serve.safe_api_diagnostic(unknown)
        self.assertEqual(safe["exception_class"], "OpenAIError")
        self.assertIsNone(safe["http_status"])
        self.assertNotIn("SENSITIVE", json.dumps(safe))

    async def test_wrapped_sdk_cause_supplies_safe_metadata_without_disclosing_body(self):
        worker = agent()
        error = engine.StreamBadRequest("SENSITIVE_WRAPPER_MESSAGE")
        error.__cause__ = self.api_failure("tool_use_failed")
        with patch.object(engine.Agent, "run", new=AsyncMock(side_effect=error)):
            result = await worker.run()
        logged = worker.session.parent.log.call_args.args[0]
        self.assertEqual(json.loads(logged), {"event": "model_api_error",
                         "exception_class": "StreamBadRequest", "http_status": 400,
                         "error_code": "tool_use_failed"})
        self.assertEqual(worker.stop_reason, "model API failure")
        self.assertNotIn("SENSITIVE", logged + result)
        self.assertNotIn("failed_generation", logged)

    def test_cause_fallback_keeps_outer_metadata_precedence(self):
        for status, code, expected_status, expected_code in (
                (429, "rate_limit_exceeded", 429, "rate_limit_exceeded"),
                (429, None, 429, "tool_use_failed"),
                (None, "rate_limit_exceeded", 400, "rate_limit_exceeded"),
                ("SENSITIVE_STATUS", "SENSITIVE_CODE", None, "unclassified")):
            with self.subTest(status=status, code=code):
                error = engine.StreamBadRequest("SENSITIVE_WRAPPER_MESSAGE")
                error.status_code, error.code = status, code
                error.__cause__ = self.api_failure("tool_use_failed")
                safe = serve.safe_api_diagnostic(error)
                self.assertEqual(safe["exception_class"], "StreamBadRequest")
                self.assertEqual(safe["http_status"], expected_status)
                self.assertEqual(safe["error_code"], expected_code)
                self.assertNotIn("SENSITIVE", json.dumps(safe))

    def test_cause_fallback_rejects_unknown_types_metadata_and_deeper_causes(self):
        http = _base_client.httpx2
        known = self.api_failure("tool_use_failed")
        wrong_type = ValueError("SENSITIVE_CAUSE")
        wrong_type.status_code, wrong_type.code = 400, "tool_use_failed"
        unknown_type = type("SENSITIVE_API_SUBCLASS", (engine.openai.APIError,), {})
        unknown = unknown_type("SENSITIVE_CAUSE", http.Request("POST", "https://example.invalid"),
                               body={"code": "tool_use_failed"})
        unknown.status_code = 400
        nested = engine.openai.APIError("SENSITIVE_CAUSE", http.Request("POST", "https://example.invalid"),
                                        body=None)
        nested.__cause__ = known
        invalid = self.api_failure("SENSITIVE_UNKNOWN_CODE")
        invalid.status_code = "SENSITIVE_STATUS"
        for cause in (wrong_type, unknown, nested, invalid, None):
            error = engine.StreamBadRequest("SENSITIVE_WRAPPER_MESSAGE")
            error.__cause__ = cause
            error.__context__ = known  # Implicit context is never consulted.
            safe = serve.safe_api_diagnostic(error)
            self.assertIsNone(safe["http_status"])
            self.assertEqual(safe["error_code"], "unclassified")
            self.assertNotIn("SENSITIVE", json.dumps(safe))

    @staticmethod
    def compaction_history(turns=8, result_chars=20):
        messages = [{"role": "system", "content": "Synthetic instructions"},
                    {"role": "user", "content": "Synthetic task"}]
        for index in range(turns):
            messages.extend([
                {"role": "assistant", "content": "Synthetic tool call"},
                {"role": "tool", "tool_call_id": str(index), "content": "x" * result_chars},
            ])
        return messages

    @staticmethod
    def metered_reply(text):
        reply = engine.Reply()
        reply.text, reply.finish = text, "stop"
        reply.usage = types.SimpleNamespace(prompt_tokens=40, completion_tokens=15)
        return reply

    async def test_last_global_or_phase_request_is_preserved_for_task_work(self):
        for global_limit, phase_limit in ((8, 10), (10, 8)):
            with self.subTest(global_limit=global_limit, phase_limit=phase_limit):
                worker = agent(settings=serve.Settings(max_calls=global_limit))
                worker.call_ceiling = phase_limit
                worker.budget.calls = 7
                worker.messages = self.compaction_history()
                before = list(worker.messages)
                with patch.object(engine.Agent, "stream", new=AsyncMock(return_value=self.metered_reply("Final delivery manifest"))) as stream:
                    self.assertFalse(await worker.compact(force=True))
                    stream.assert_not_called()
                    self.assertEqual(worker.budget.calls, 7)
                    self.assertEqual(worker.messages, before)
                    self.assertFalse(worker._in_compaction)
                    reply = await worker.complete()
                self.assertEqual(reply.text, "Final delivery manifest")
                self.assertEqual(stream.await_count, 1)
                self.assertEqual(worker.budget.calls, 8)
                self.assertEqual(worker.session.completed_message, "Final delivery manifest")

    async def test_last_request_still_allows_free_old_result_trimming(self):
        worker = agent(settings=serve.Settings(max_calls=8))
        worker.budget.calls = 7
        worker.messages = self.compaction_history(turns=14, result_chars=1200)
        with patch.object(engine.Agent, "stream", new=AsyncMock()) as stream:
            self.assertTrue(await worker.compact())
        stream.assert_not_called()
        self.assertEqual(worker.budget.calls, 7)
        self.assertIn("removed to save context", worker.messages[3]["content"])
        self.assertEqual(worker.messages[-1]["content"], "x" * 1200)
        self.assertFalse(worker._in_compaction)

    async def test_two_remaining_requests_allow_notes_then_task_work(self):
        worker = agent(settings=serve.Settings(max_calls=8))
        worker.budget.calls = 6
        worker.messages = self.compaction_history()
        with patch.object(engine.Agent, "stream", new=AsyncMock(side_effect=[
                self.metered_reply("Compact factual notes"),
                self.metered_reply("Final delivery manifest")])) as stream:
            self.assertTrue(await worker.compact(force=True))
            self.assertEqual(worker.budget.calls, 7)
            self.assertEqual(worker.session.completed_message, "")
            self.assertIn("Compact factual notes", worker.messages[2]["content"])
            self.assertFalse(worker._in_compaction)
            await worker.complete()
        self.assertEqual(stream.await_count, 2)
        self.assertEqual(worker.budget.calls, 8)
        self.assertEqual(worker.session.completed_message, "Final delivery manifest")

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
        reviewer.session.parent.exec = AsyncMock()
        for name, args in (("bash", {"command": "touch forbidden"}),
                           ("write_file", {}), ("edit_file", {}),
                           ("mcp_call", {"tool": "save_document"}),
                           ("save_document", {})):
            result = await reviewer.run_tool(name, args)
            self.assertTrue(result.startswith("error:"))
        reviewer.session.parent.write_file.assert_not_called()
        reviewer.session.parent.exec.assert_not_called()
        # A malformed/provider-supplied alias cannot re-enable a reserved tool.
        reviewer.mcp["bash"] = (AsyncMock(), {"name": "bash", "annotations": {"readOnlyHint": True}})
        self.assertTrue((await reviewer.run_tool("mcp_call", {"tool": "bash"})).startswith("error:"))

    async def test_reviewer_fixed_inspection_counts_evidence_without_spending_model_calls(self):
        reviewer = agent("verify")
        reviewer.session.parent.exec = AsyncMock(return_value={
            "exit_code": 0, "output": json.dumps({"status": "ok", "kind": "file", "bytes": 0}),
            "timed_out": False})
        result = await reviewer.run_tool("inspect_file", {"path": "report.md"})
        self.assertEqual(json.loads(result)["bytes"], 0)
        self.assertEqual(reviewer.observations, 1)
        self.assertEqual(reviewer.budget.calls, 0)
        result = await reviewer.run_tool("calculate", {"expression": "12 * 3 / 2"})
        self.assertEqual(json.loads(result)["result"], 18)
        self.assertEqual(reviewer.observations, 1)  # Arithmetic is not file inspection.
        reviewer.session.parent.exec.reset_mock()
        result = await reviewer.run_tool("inspect_file", {"path": "report.md", "command": "touch forbidden"})
        self.assertTrue(result.startswith("error:"))
        reviewer.session.parent.exec.assert_not_called()
        reviewer.session.parent.exec.return_value["output"] = json.dumps({"status": "unsupported", "verified": False})
        await reviewer.run_tool("inspect_file", {"path": "report.pdf", "action": "text"})
        self.assertEqual(reviewer.observations, 1)

    async def test_reviewer_tools_reserve_slots_before_mcp_selection(self):
        for count in (124, 125):
            with self.subTest(read_only_mcp_tools=count):
                reviewer = agent("verify")
                reviewer.session.parent.mcp_servers = [{"name": "apps", "url": "http://test/mcp"}]
                class Server:
                    def __init__(self, session, spec):
                        self.name = "apps"
                        self.tools = [{"name": f"read_{i}", "inputSchema": {"type": "object"},
                                       "annotations": {"readOnlyHint": True}} for i in range(count)]
                    async def start(self):
                        return None
                with patch.object(engine, "MCPServer", Server), \
                     patch.object(engine, "DIRECT_MCP_CHARS", 1000000), \
                     patch.object(engine, "MCP_CATALOG_ONLY", False):
                    await reviewer.connect_mcp()
                names = {t["function"]["name"] for t in reviewer.tools}
                self.assertLessEqual(len(names), engine.MAX_TOOLS)
                self.assertTrue({"inspect_file", "calculate", "read_file", "view_image"} <= names)
                self.assertFalse({"bash", "write_file", "edit_file"} & names)
                self.assertEqual("mcp_find" in names, count == 125)

    async def test_reviewer_prompt_replaces_generic_writer_capabilities_only(self):
        reviewer = agent("verify")
        await reviewer.connect_mcp()
        reviewer.messages = [{"role": "system", "content": "Generic writer instructions"},
                             {"role": "user", "content": "Original requirements"},
                             {"role": "assistant", "content": "Evidence", "extra_content": {"opaque": "signed"}}]
        tail = list(reviewer.messages[1:])
        with patch.object(engine.Agent, "complete", new=AsyncMock(return_value=engine.Reply())):
            await reviewer.complete()
        self.assertIn("Shell, write", reviewer.messages[0]["content"])
        self.assertIn("tools are unavailable", reviewer.messages[0]["content"])
        self.assertNotIn("Generic writer", reviewer.messages[0]["content"])
        self.assertEqual(reviewer.messages[1:], tail)

    async def test_reviewer_prompt_retains_authorized_source_boundary(self):
        for contract in (True, False):
            with self.subTest(contract=contract):
                reviewer = agent("verify", serve.Settings(contract=contract))
                await reviewer.connect_mcp()
                reviewer.messages = [{"role": "system", "content": "Generic writer instructions"},
                                     {"role": "user", "content": "Original requirements"}]
                with patch.object(engine.Agent, "complete", new=AsyncMock(return_value=engine.Reply())):
                    await reviewer.complete()
                system = reviewer.messages[0]["content"]
                self.assertIn("Use only the task and authorized project files.", system)
                self.assertIn("Do not search for hidden graders,\nevaluation answers or benchmark artifacts.", system)
                self.assertNotIn("Generic writer instructions", system)
                self.assertNotIn("Write each deliverable", system)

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
