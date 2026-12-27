"""Real SDK/SSE recovery regressions using in-memory HTTP only."""
import asyncio
from contextlib import asynccontextmanager
import copy
import json
import os
from pathlib import Path
import sys
import types
import unittest
from unittest.mock import AsyncMock, patch

from openai import _base_client

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import engine
import serve
import taskbridge
import test_harness as harness
import test_protocol_integration as protocol

SECRET = "SENSITIVE_FAILED_GENERATION_AND_TASK_SENTINEL"


def failure(code="tool_use_failed", status=200, partial=False):
    error = {"error": {"type": "invalid_request_error", "code": code,
                       "message": SECRET, "failed_generation": SECRET, "param": SECRET}}
    if status != 200:
        return status, json.dumps(error), "application/json"
    prefix = ("data: " + protocol.chunk({"content": SECRET, "tool_calls": [{
        "index": 0, "id": "failed-call", "type": "function",
        "function": {"name": "write_file", "arguments": SECRET}}]}).model_dump_json(exclude_none=True)
              + "\n\n") if partial else ""
    return 200, prefix + "data: " + json.dumps(error) + "\n\ndata: [DONE]\n\n", "text/event-stream"


def success(**kwargs):
    return 200, "".join("data: " + item.model_dump_json(exclude_none=True) + "\n\n"
                        for item in protocol.turn(**kwargs)) + "data: [DONE]\n\n", "text/event-stream"


@asynccontextmanager
async def sdk(scripts):
    """The actual SDK serializes requests and parses mocked streamed responses."""
    http = _base_client.httpx2
    captured = []

    def handle(request):
        captured.append(json.loads(request.content))
        if len(captured) > len(scripts):
            raise AssertionError("Unexpected extra model attempt")
        status, body, content_type = scripts[len(captured)-1]
        return http.Response(status, content=body.encode(), headers={
            "content-type": content_type, "x-private": SECRET})

    async with http.AsyncClient(transport=http.MockTransport(handle)) as transport:
        async with engine.openai.AsyncOpenAI(api_key=SECRET, base_url="https://example.invalid/v1",
                                            max_retries=0, http_client=transport) as client:
            with patch.object(engine, "client", client), patch.object(engine, "RETRY_WAITS", ()):
                yield captured


def worker(settings=None, role="work", allowance=None):
    settings = settings or serve.Settings(images=False, max_calls=8, max_output_tokens=8192)
    parent = harness.Session()
    phase = serve.PhaseSession(parent, parent.instruction, 3600, propagate_final=role != "verify")
    agent = serve.PhaseAgent(phase, serve.Budget(settings), role, settings,
                            settings.max_calls if allowance is None else allowance,
                            settings.max_output_tokens)
    agent.output_ceiling = 1024
    agent.messages = [{"role": "system", "content": "Synthetic tool test"},
                      {"role": "user", "content": parent.instruction}]
    return agent


class ToolRecoveryTests(unittest.IsolatedAsyncioTestCase):
    async def test_sdk_failure_then_tool_roundtrip_preserves_protocol_and_usage(self):
        ws = protocol.EvaluatorSocket()
        scripts = [failure(partial=True), success(tool="write_file", arguments={
            "path": "report.md", "content": protocol.REPORT}),
            success(tool="read_file", arguments={"path": "report.md"}), success(text=protocol.MANIFEST)]
        async with sdk(scripts) as requests:
            with patch.dict(os.environ, {"MAX_OUTPUT_TOKENS": "1024"}), \
                 patch.object(serve.Settings, "from_env", return_value=serve.Settings(
                     verify=False, images=False, max_calls=4, max_output_tokens=8192)):
                await asyncio.wait_for(taskbridge._session(ws, serve.solve), 5)
        self.assertEqual(len(requests), 4)
        self.assertEqual(ws.files["/app/report.md"], protocol.REPORT.encode())
        self.assertIn(protocol.MANIFEST, ws.sent[-1]["final_message"])
        self.assertEqual(requests[1]["messages"][:-1], requests[0]["messages"])
        self.assertEqual(requests[1]["messages"][-1]["content"], serve.TOOL_USE_RECOVERY_NOTE)
        self.assertEqual(sum(m.get("content") == serve.TOOL_USE_RECOVERY_NOTE
                             for m in requests[-1]["messages"]), 1)
        signed = next(m for m in requests[-1]["messages"] if m.get("tool_calls"))
        self.assertEqual(signed["tool_calls"][0]["extra_content"]["google"]["thought_signature"], "opaque-test-signature")
        self.assertNotIn(SECRET, json.dumps(requests) + json.dumps(ws.sent))
        self.assertNotIn("failed_generation", json.dumps(requests) + json.dumps(ws.sent))
        summaries = [m["text"] for m in ws.sent if m["type"] == "log" and m["text"].startswith("usage_summary:")]
        self.assertEqual(summaries, ["usage_summary:calls=4;output_charged=1069;input_observed=120;unmetered_calls=1"])
        self.assertEqual(len([m for m in ws.sent if m["type"] == "usage"]), 3)

    async def test_recovery_once_per_phase_even_after_an_intervening_success(self):
        current = worker(role="repair")
        current.session.record_completed("Previously completed delivery manifest")
        scripts = [failure(), success(tool="read_file", arguments={"path":"input.txt"}), failure()]
        async with sdk(scripts) as requests:
            reply = await current.complete(reserve=0)
            current.messages.extend([reply.message(), {"role":"tool", "tool_call_id":"call-read_file", "content":"Synthetic input"}])
            with self.assertRaises(engine.StreamBadRequest):
                await current.complete(reserve=0)
        self.assertEqual(len(requests), 3)
        self.assertEqual(current.budget.calls, 3)
        self.assertEqual(current.budget.unmetered_calls, 2)
        self.assertEqual(current.session.completed_message, "Previously completed delivery manifest")
        self.assertEqual(current.session.parent.final_message, "Previously completed delivery manifest")
        self.assertEqual(current.session.parent.log.await_count, 1)
        self.assertNotIn(SECRET, json.dumps(current.messages))

    async def test_other_api_errors_receive_no_added_recovery(self):
        for code, status in [("invalid_api_key",401), ("rate_limit_exceeded",429),
                             ("tool_use_failed",401), ("tool_use_failed",429),
                             ("invalid_request_error",400), (SECRET,400), (SECRET,200)]:
            with self.subTest(status=status, known_code=code != SECRET):
                current = worker()
                before = copy.deepcopy(current.messages)
                async with sdk([failure(code,status)]) as requests:
                    with self.assertRaises(engine.openai.OpenAIError):
                        await current.complete(reserve=0)
                self.assertEqual(len(requests), 1)
                self.assertEqual(current.messages, before)
                self.assertFalse(current._tool_use_recovery_used)
                current.session.parent.log.assert_not_awaited()

    async def test_retry_keeps_signed_history_images_and_pacing(self):
        current = worker(serve.Settings(images=True, max_calls=4, max_output_tokens=8192,
                                        min_request_interval_sec=65), role="repair")
        current.session.record_completed("Prior saved delivery manifest")
        signed = {"role":"assistant", "content":None, "reasoning_content":"synthetic saved field",
                  "extra_content":{"opaque":"signed-turn"}, "tool_calls":[{
                      "id":"saved-call", "type":"function", "extra_content":{"opaque":"signed-call"},
                      "function":{"name":"read_file", "arguments":"{\"path\":\"input.txt\"}",
                                  "extra_content":{"opaque":"signed-function"}}}]}
        current.messages.extend([signed, {"role":"tool", "tool_call_id":"saved-call", "content":"Synthetic input"}])
        before = copy.deepcopy(current.messages)
        image = {"role":"user", "content":[{"type":"text", "text":"Synthetic diagram"},
                 {"type":"image_url", "image_url":{"url":"data:image/png;base64,c3ludGhldGlj"}}]}
        original_image = copy.deepcopy(image)
        current.pending_images = [image]
        clock = [100.0]
        async def advance(delay):
            clock[0] += delay
        with patch.object(serve, "time", types.SimpleNamespace(monotonic=lambda:clock[0])), \
             patch.object(serve.asyncio, "sleep", new=AsyncMock(side_effect=advance)) as sleep:
            async with sdk([failure(partial=True),success(tool="read_file",arguments={"path":"input.txt"})]) as requests:
                await current.complete(reserve=0)
        sleep.assert_awaited_once_with(65)
        self.assertEqual(current.messages[:-2], before)
        self.assertEqual(image, original_image)
        self.assertEqual(current.active_images, [image])
        for request in requests:
            self.assertEqual(request["messages"][:len(before)], before)
            self.assertIn(original_image, request["messages"])
        self.assertEqual(current.budget.calls, 2)
        self.assertEqual(current.budget.output_charged, 1039)
        self.assertEqual(current.budget.input_observed, 40)
        self.assertEqual(current.session.parent.final_message, "Prior saved delivery manifest")
        self.assertNotIn(SECRET, json.dumps(requests))

    async def test_no_capacity_stops_without_second_transport_request(self):
        cases = [
            (serve.Settings(max_calls=1,max_output_tokens=8192), 1, "phase request limit"),
            (serve.Settings(max_calls=1,max_output_tokens=8192), 4, "request limit"),
            (serve.Settings(max_calls=4,max_output_tokens=1024), 4, "phase output-token limit"),
        ]
        for settings, allowance, expected in cases:
            with self.subTest(expected=expected):
                current = worker(settings,allowance=allowance)
                async with sdk([failure()]) as requests:
                    with self.assertRaisesRegex(serve.BudgetStop,expected):
                        await current.complete(reserve=0)
                self.assertEqual(len(requests),1)
                self.assertEqual(current.budget.calls,1)
                self.assertEqual(current.budget.unmetered_calls,1)
                self.assertEqual(current.budget.output_charged,1024)

    async def test_recovery_note_is_included_in_request_size_guard(self):
        current = worker()
        cap = current.request_size_bytes(current.messages,"auto")
        current.settings = serve.dataclasses.replace(current.settings,request_max_bytes=cap)
        async with sdk([failure()]) as requests:
            with self.assertRaisesRegex(serve.BudgetStop,"request size limit"):
                await current.complete(reserve=0)
        self.assertEqual(len(requests),1)
        self.assertEqual(current.budget.calls,1)
        self.assertEqual(current.messages[1]["content"],current.session.instruction)

    async def test_pacing_deadline_can_prevent_the_recovery_attempt(self):
        current = worker(serve.Settings(max_calls=4,max_output_tokens=8192,min_request_interval_sec=65))
        async with sdk([failure()]) as requests:
            current.session.parent.time_left = lambda:30 if requests else 3600
            with patch.object(serve.asyncio,"sleep",new=AsyncMock()) as sleep:
                with self.assertRaisesRegex(serve.BudgetStop,"phase deadline"):
                    await current.complete(reserve=0)
        self.assertEqual(len(requests),1)
        self.assertEqual(current.budget.calls,1)
        sleep.assert_not_awaited()


if __name__ == "__main__":
    unittest.main()
