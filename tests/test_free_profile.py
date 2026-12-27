"""Opt-in free-pilot controls; no network, model or real pacing waits."""
import copy
import os
import sys
import types
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import engine
import serve


class Session:
    instruction = "The full task instruction must be retained."
    workdir = "/app"
    limits = {}
    mcp_servers = []
    final_message = ""
    log = AsyncMock()
    usage = AsyncMock()

    def time_left(self):
        return 3600


def make_agent(settings):
    facade = serve.PhaseSession(Session(), Session.instruction, 3000)
    return serve.PhaseAgent(facade, serve.Budget(settings), "work", settings, 10, 100000)


class FreeProfileTests(unittest.IsolatedAsyncioTestCase):
    async def test_oversize_instruction_fails_before_transmission_without_mutation(self):
        worker = make_agent(serve.Settings(request_max_bytes=1000))
        messages = [{"role": "user", "content": "Do not trim this. " * 1000}]
        before = copy.deepcopy(messages)
        with patch.object(engine.Agent, "stream", new=AsyncMock()) as stream:
            with self.assertRaisesRegex(serve.BudgetStop, "task instruction preserved"):
                await worker.stream(messages, "auto", 0)
        stream.assert_not_called()
        self.assertEqual(worker.budget.calls, 0)
        self.assertEqual(messages, before)

    async def test_request_envelope_includes_tool_schemas_and_responses_conversion(self):
        worker = make_agent(serve.Settings(request_max_bytes=4000))
        messages = [{"role": "user", "content": "Small task"}]
        worker.tools = [engine.tool("large", "x" * 5000, [])]
        for responses in (False, True):
            worker.responses = responses
            self.assertGreater(worker.request_size_bytes(messages, "auto"), 5000)
            with patch.object(engine.Agent, "stream", new=AsyncMock()) as stream:
                with self.assertRaisesRegex(serve.BudgetStop, "request size limit"):
                    await worker.stream(messages, "auto", 0)
            stream.assert_not_called()

    async def test_pacing_waits_shared_interval_without_real_sleep(self):
        settings = serve.Settings(min_request_interval_sec=65)
        budget = serve.Budget(settings, last_request_started=100)
        with patch.object(serve, "time", types.SimpleNamespace(monotonic=lambda: 110)), \
             patch.object(serve.asyncio, "sleep", new=AsyncMock()) as sleep:
            await budget.wait_for_slot(Session(), 180)
        sleep.assert_awaited_once_with(55)

    async def test_pacing_declines_when_phase_deadline_cannot_fit_wait(self):
        settings = serve.Settings(min_request_interval_sec=65)
        budget = serve.Budget(settings, last_request_started=100)
        session = Session()
        session.time_left = lambda: 30
        with patch.object(serve, "time", types.SimpleNamespace(monotonic=lambda: 110)), \
             patch.object(serve.asyncio, "sleep", new=AsyncMock()) as sleep:
            with self.assertRaisesRegex(serve.BudgetStop, "phase deadline"):
                await budget.wait_for_slot(session, 10)
        sleep.assert_not_called()
        self.assertEqual(budget.calls, 0)

    async def test_catalog_only_mode_holds_names_and_schemas_locally(self):
        class MCPServer:
            def __init__(self, session, spec):
                self.name = "apps"
                self.tools = [{"name": "read_long_document", "description": "Read a document",
                               "inputSchema": {"type": "object", "properties": {"id": {"type": "string"}}}}]

            async def start(self):
                pass

        worker = make_agent(serve.Settings(images=False))
        worker.session.parent.mcp_servers = [{"name": "apps", "url": "http://127.0.0.1/mcp"}]
        with patch.object(engine, "MCP_CATALOG_ONLY", True), \
             patch.object(engine, "MCPServer", MCPServer):
            prompt = await worker.connect_mcp()
        names = {tool["function"]["name"] for tool in worker.tools}
        self.assertIn("mcp_find", names)
        self.assertIn("mcp_call", names)
        self.assertNotIn("apps__read_long_document", names)
        self.assertNotIn("read_long_document", prompt)
        schema = worker.find_mcp("read document")
        self.assertIn("apps__read_long_document", schema)
        self.assertIn('"id": {"type": "string"}', schema)

    async def test_default_controls_remain_disabled_and_invalid_values_fail(self):
        settings = serve.Settings()
        self.assertEqual(settings.request_max_bytes, 0)
        self.assertEqual(settings.min_request_interval_sec, 0)
        for value in ("nan", "inf", "-1"):
            with patch.dict(os.environ, {"PLE_MIN_REQUEST_INTERVAL_SEC": value}):
                with self.assertRaises(ValueError):
                    serve.Settings.from_env()
        for value in ("0.5", "nan", "inf", "-1"):
            with patch.dict(os.environ, {"PLE_REQUEST_MAX_BYTES": value}):
                with self.assertRaises(ValueError):
                    serve.Settings.from_env()


if __name__ == "__main__":
    unittest.main()
