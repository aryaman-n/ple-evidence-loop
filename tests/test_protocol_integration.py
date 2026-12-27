"""In-memory protocol integration: real bridge, streaming decoder and tool loop.

The transports implement WebSocket/SDK interfaces without opening a socket or
calling a model. Files below live only in the simulated task-container dictionary.
"""
import asyncio
import base64
import copy
import io
import json
import sys
import unittest
from contextlib import redirect_stderr
from pathlib import Path
from unittest.mock import patch

from openai.types.chat import ChatCompletionChunk
from openai import _base_client

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import engine
import serve
import taskbridge


TASK = {"type": "task", "protocol": 1, "session": "offline-test",
        "instruction": "Write report.md with the force and its units, then reopen it.",
        "workdir": "/app", "limits": {"agent_timeout_sec": 3600}, "mcp_servers": []}
REPORT = "Force = 12 N\n"
MANIFEST = "Saved /app/report.md: Force = 12 N. Reopened and checked units."


class EvaluatorSocket:
    """WebSocket duck type that answers protocol requests like a tiny evaluator."""

    def __init__(self, first=None):
        self.incoming = asyncio.Queue()
        self.incoming.put_nowait(json.dumps(TASK if first is None else first))
        self.sent = []
        self.files = {}

    async def recv(self):
        return await self.incoming.get()

    def __aiter__(self):
        return self

    async def __anext__(self):
        return await self.recv()

    async def cancel(self):
        await self.incoming.put(json.dumps({"type": "cancel", "reason": "timeout"}))

    async def send(self, frame):
        self.assert_text(frame)
        message = json.loads(frame)
        self.sent.append(message)
        kind = message["type"]
        response = {"type": "result", "id": message.get("id"), "ok": True}
        if kind == "write_file":
            data = base64.b64decode(message["content_b64"], validate=True)
            path = message["path"]
            self.files[path] = (self.files.get(path, b"") if message.get("append") else b"") + data
            response["size"] = len(self.files[path])
        elif kind == "read_file":
            data = self.files[message["path"]]
            response.update(content_b64=base64.b64encode(data).decode(), size=len(data), truncated=False)
        elif kind == "exec":
            response.update(exit_code=0, output="ok", timed_out=False, truncated=False)
        else:
            return
        await self.incoming.put(json.dumps(response))

    @staticmethod
    def assert_text(frame):
        if not isinstance(frame, str):
            raise AssertionError("protocol requires UTF-8 JSON text frames")


def chunk(delta=None, finish=None, usage=None):
    return ChatCompletionChunk.model_validate({
        "id": "offline-completion", "created": 0, "model": "offline-model",
        "object": "chat.completion.chunk",
        "choices": [] if usage else [{"index": 0, "delta": delta or {}, "finish_reason": finish}],
        "usage": usage,
    })


def turn(tool=None, arguments=None, text=""):
    chunks = []
    if text:
        chunks += [chunk({"role": "assistant", "content": text[:len(text)//2]}),
                   chunk({"content": text[len(text)//2:]})]
    if tool:
        encoded = json.dumps(arguments)
        split = len(encoded) // 2
        chunks += [chunk({"tool_calls": [{
            "index": 0, "id": f"call-{tool}", "type": "function",
            "function": {"name": tool, "arguments": encoded[:split]},
            "extra_content": {"google": {"thought_signature": "opaque-test-signature"}},
        }]}), chunk({"tool_calls": [{"index": 0, "function": {"arguments": encoded[split:]}}]})]
    chunks += [chunk(finish="tool_calls" if tool else "stop"), chunk(usage={
        "prompt_tokens": 40, "completion_tokens": 15, "total_tokens": 55,
        "prompt_tokens_details": {"cached_tokens": 10},
    })]
    return chunks


class ModelTransport:
    def __init__(self, scripts, cancel_socket=None, cancel_prefix=""):
        self.scripts = list(scripts)
        self.requests = []
        self.cancel_socket = cancel_socket
        self.cancelled = False
        self.cancel_prefix = cancel_prefix

    async def create(self, **request):
        self.requests.append(copy.deepcopy(request))
        if self.scripts:
            script = self.scripts.pop(0)
            async def stream():
                for item in script:
                    yield item
            return stream()
        if self.cancel_socket:
            async def stopped_stream():
                if self.cancel_prefix:
                    yield chunk({"content": self.cancel_prefix})
                await self.cancel_socket.cancel()
                try:
                    await asyncio.Future()
                except asyncio.CancelledError:
                    self.cancelled = True
                    raise
                if False:
                    yield None
            return stopped_stream()
        raise AssertionError("unexpected extra model call")


class ProtocolIntegrationTests(unittest.IsolatedAsyncioTestCase):
    async def assert_sdk_reasoning_roundtrip(self, field, *, budget_hints=False):
        """Use the real SDK JSON serializer/SSE parser with an in-memory server."""
        http = _base_client.httpx2
        ws = EvaluatorSocket()
        captured = []
        signed_block = {"type": "thinking", "thinking": "synthetic opaque data",
                        "signature": "opaque-signed-block"}
        other = "reasoning" if field == "reasoning_content" else "reasoning_content"
        fragments = [chunk({field: "synthetic-a", other: "", "channel": "analysis",
                            "provider_specific_fields": {"thinking_blocks": [signed_block]},
                            "extra_content": {"opaque": "turn-signature"}}),
                     chunk({field: "-b"})]
        tools = turn("write_file", {"path": "report.md", "content": REPORT})
        tool_delta = tools[0].model_dump(exclude_none=True)
        tool_delta["choices"][0]["delta"]["tool_calls"][0]["function"]["extra_content"] = {
            "opaque": "function-signature"}
        tools[0] = ChatCompletionChunk.model_validate(tool_delta)
        scripts = [fragments + tools, turn(text="Saved /app/report.md.")]

        def handle(request):
            captured.append(json.loads(request.content))
            if len(captured) == 2:
                message = next(m for m in captured[-1]["messages"] if m.get("tool_calls"))
                # A strict provider rejects the wrong name, as the live field
                # probe did; this fixture never makes a network connection.
                if message.get(field) != "synthetic-a-b" or other in message or "channel" in message:
                    return http.Response(400, json={"error": {
                        "message": "unexpected assistant field", "code": "unsupported_parameter"}})
            body = "".join("data: " + item.model_dump_json(exclude_none=True) + "\n\n"
                           for item in scripts[len(captured) - 1]) + "data: [DONE]\n\n"
            return http.Response(200, content=body.encode(),
                                 headers={"content-type": "text/event-stream"})

        async with http.AsyncClient(transport=http.MockTransport(handle)) as transport:
            async with engine.openai.AsyncOpenAI(api_key="offline-test-key", base_url="https://example.invalid/v1",
                                                max_retries=0, http_client=transport) as client:
                with patch.object(engine, "client", client), \
                     patch.object(serve.Settings, "from_env", return_value=serve.Settings(
                         verify=False, images=False, request_budget_hints=budget_hints)):
                    await asyncio.wait_for(taskbridge._session(ws, serve.solve), 5)
                await asyncio.sleep(0)
        self.assertEqual(len(captured), 2)
        if budget_hints:
            for index, request in enumerate(captured):
                self.assertEqual(request["messages"][1]["content"], TASK["instruction"])
                self.assertIn(f"at most {96 - index} model request attempts",
                              request["messages"][-1]["content"])
                self.assertEqual(sum(m.get("content", "").startswith("Harness budget:")
                                     for m in request["messages"] if isinstance(m.get("content"), str)), 1)
            self.assertEqual(captured[1]["messages"][-2]["role"], "tool")
        self.assertIn("Saved /app/report.md.", ws.sent[-1]["final_message"])
        message = next(m for m in captured[1]["messages"] if m.get("tool_calls"))
        self.assertEqual(message[field], "synthetic-a-b")
        self.assertNotIn(other, message)
        self.assertNotIn("channel", message)
        self.assertEqual(message["provider_specific_fields"]["thinking_blocks"], [signed_block])
        self.assertEqual(message["extra_content"], {"opaque": "turn-signature"})
        call = message["tool_calls"][0]
        self.assertEqual(call["extra_content"]["google"]["thought_signature"], "opaque-test-signature")
        self.assertEqual(call["function"]["extra_content"], {"opaque": "function-signature"})
        self.assertEqual(ws.files["/app/report.md"], REPORT.encode())
        self.assertFalse(any('"event": "model_api_error"' in m.get("text", "")
                             for m in ws.sent if m["type"] == "log"))

    async def test_sdk_roundtrip_preserves_reasoning_field_and_signed_extensions(self):
        await self.assert_sdk_reasoning_roundtrip("reasoning")

    async def test_sdk_roundtrip_preserves_reasoning_content_and_signed_extensions(self):
        self.assertEqual(engine.Reply().reasoning_field, "reasoning_content")
        await self.assert_sdk_reasoning_roundtrip("reasoning_content")

    async def test_sdk_budget_hint_follows_tool_result_and_preserves_signed_extensions(self):
        await self.assert_sdk_reasoning_roundtrip("reasoning", budget_hints=True)

    async def test_sdk_stream_error_cause_logs_only_allowlisted_metadata(self):
        """Exercise the real SDK's SSE APIError and engine wrapper without network."""
        http = _base_client.httpx2
        secret = "SENSITIVE_KEY_AND_PRIVATE_TASK_SENTINEL"
        for code, expected_code in (("tool_use_failed", "tool_use_failed"),
                                    (secret, "unclassified")):
            with self.subTest(known_code=code == "tool_use_failed"):
                ws = EvaluatorSocket()
                requests = []

                def handle(request):
                    requests.append(request)
                    error = {"error": {"type": "invalid_request_error", "code": code,
                                       "message": secret, "param": secret,
                                       "failed_generation": secret}}
                    body = "data: " + json.dumps(error) + "\n\ndata: [DONE]\n\n"
                    return http.Response(200, content=body.encode(), headers={
                        "content-type": "text/event-stream", "x-private": secret})

                async with http.AsyncClient(transport=http.MockTransport(handle)) as transport:
                    async with engine.openai.AsyncOpenAI(
                            api_key=secret, base_url="https://example.invalid/v1",
                            max_retries=0, http_client=transport) as client:
                        with patch.object(engine, "client", client), \
                             patch.object(serve.Settings, "from_env", return_value=serve.Settings(
                                 verify=False, images=False)):
                            await asyncio.wait_for(taskbridge._session(ws, serve.solve), 5)
                        await asyncio.sleep(0)
                recoveries = int(code == "tool_use_failed")
                self.assertEqual(len(requests), 1 + recoveries)
                diagnostics = [json.loads(m["text"]) for m in ws.sent
                               if m["type"] == "log" and m.get("text", "").startswith("{")]
                expected = ([{"event": "tool_use_recovery_requested", "role": "work",
                              "error_code": "tool_use_failed", "recovery_count": 1,
                              "calls_used": 1}] if recoveries else [])
                expected += [{"event": "model_api_error",
                                 "exception_class": "StreamBadRequest", "http_status": None,
                                 "error_code": expected_code}]
                self.assertEqual(diagnostics, expected)
                self.assertNotIn(secret, json.dumps(ws.sent))
                self.assertNotIn("failed_generation", json.dumps(ws.sent))
                self.assertIn("model API failure", ws.sent[-1]["final_message"])

    async def run_session(self, ws, transport, handler=serve.solve, *, verify=False, settings=None):
        settings = settings or serve.Settings(verify=verify, images=False)
        with patch.object(engine.client.chat.completions, "create", transport.create), \
             patch.object(serve.Settings, "from_env", return_value=settings):
            await asyncio.wait_for(taskbridge._session(ws, handler), 5)
        await asyncio.sleep(0)  # let taskbridge's cancelled reader drain

    async def test_streamed_tools_write_reopen_then_done(self):
        ws = EvaluatorSocket()
        model = ModelTransport([
            turn("write_file", {"path": "report.md", "content": REPORT}),
            turn("read_file", {"path": "report.md"}),
            turn(text=MANIFEST),
        ])
        await self.run_session(ws, model)
        requests = [m for m in ws.sent if m["type"] in ("write_file", "read_file")]
        self.assertEqual([m["type"] for m in requests], ["write_file", "read_file"])
        self.assertEqual(len({m["id"] for m in requests}), 2)
        self.assertEqual(ws.files["/app/report.md"], REPORT.encode())
        self.assertEqual(ws.sent[-1]["type"], "done")
        self.assertIn(MANIFEST, ws.sent[-1]["final_message"])
        self.assertEqual(len([m for m in ws.sent if m["type"] == "done"]), 1)
        usage = [m for m in ws.sent if m["type"] == "usage"]
        self.assertEqual(len(usage), 3)
        self.assertEqual(sum(m["output_tokens"] for m in usage), 45)
        self.assertTrue(all(m["cache_read_tokens"] == 10 for m in usage))
        # Actual streamed argument fragments and provider extensions survive replay.
        history = model.requests[1]["messages"]
        tool_turn = next(m for m in history if m.get("tool_calls"))
        call = tool_turn["tool_calls"][0]
        self.assertEqual(json.loads(call["function"]["arguments"])["content"], REPORT)
        self.assertEqual(call["extra_content"]["google"]["thought_signature"], "opaque-test-signature")
        result = next(m for m in history if m["role"] == "tool")
        self.assertEqual(result["tool_call_id"], call["id"])
        logs = "\n".join(m["text"] for m in ws.sent if m["type"] == "log")
        self.assertNotIn(REPORT.strip(), logs)

    async def test_metered_unfinished_stream_is_counted_before_retry(self):
        ws = EvaluatorSocket()
        unfinished = [item for item in turn(text="Discard this incomplete draft")
                      if not item.choices or item.choices[0].finish_reason is None]
        model = ModelTransport([
            unfinished,
            turn("write_file", {"path": "report.md", "content": REPORT}),
            turn("read_file", {"path": "report.md"}),
            turn(text=MANIFEST),
        ])
        with patch.object(engine, "RETRY_WAITS", (0,)):
            await self.run_session(ws, model)
        usage = [m for m in ws.sent if m["type"] == "usage"]
        self.assertEqual(len(model.requests), 4)
        self.assertEqual(len(usage), 4)
        self.assertEqual(sum(m["output_tokens"] for m in usage), 60)
        self.assertIn(MANIFEST, ws.sent[-1]["final_message"])
        self.assertNotIn("incomplete draft", json.dumps(model.requests[-1]["messages"]))

    async def test_compaction_usage_is_reported_once_without_replacing_manifest(self):
        ws = EvaluatorSocket()
        model = ModelTransport([turn(text="Compact factual task notes")])
        async def compact(session):
            session.final_message = MANIFEST
            phase = serve.PhaseSession(session, session.instruction, 300,
                                       propagate_final=True)
            settings = serve.Settings(images=False)
            budget = serve.Budget(settings)
            worker = serve.PhaseAgent(phase, budget, "work", settings, 10, 100000)
            worker.messages = [{"role": "system", "content": "Engineering task"},
                               {"role": "user", "content": "Requested deliverable"}]
            worker.messages += [{"role": "assistant" if i % 2 == 0 else "user",
                                 "content": f"Factual checkpoint {i}"} for i in range(16)]
            self.assertTrue(await worker.compact(force=True))
            self.assertEqual(budget.calls, 1)
            self.assertEqual(budget.output_charged, 15)
            self.assertEqual(budget.input_observed, 40)
            self.assertEqual(session.final_message, MANIFEST)
            self.assertEqual(phase.completed_message, "")
            return MANIFEST
        await self.run_session(ws, model, compact)
        usage = [m for m in ws.sent if m["type"] == "usage"]
        self.assertEqual(len(usage), 1)
        self.assertEqual(usage[0]["output_tokens"], 15)
        self.assertEqual(ws.sent[-1]["final_message"], MANIFEST)

    async def test_cancellation_preserves_file_and_latest_worker_manifest(self):
        ws = EvaluatorSocket()
        model = ModelTransport([
            turn("write_file", {"path": "report.md", "content": REPORT}, text=MANIFEST),
        ], cancel_socket=ws)
        await self.run_session(ws, model)
        self.assertEqual(ws.files["/app/report.md"], REPORT.encode())
        self.assertEqual(ws.sent[-1]["type"], "done")
        self.assertIn(MANIFEST, ws.sent[-1]["final_message"])
        self.assertTrue(model.cancelled)
        self.assertEqual(len([m for m in ws.sent if m["type"] == "done"]), 1)

    async def test_handler_failure_after_write_retains_artifact_and_summary(self):
        ws = EvaluatorSocket()
        sentinel = "SENSITIVE_SENTINEL_DO_NOT_LOG"
        async def failed(session):
            await session.write_file("/app/report.md", REPORT)
            session.final_message = MANIFEST
            raise RuntimeError(sentinel)
        stderr = io.StringIO()
        with redirect_stderr(stderr):
            await self.run_session(ws, ModelTransport([]), failed)
        self.assertEqual(ws.files["/app/report.md"], REPORT.encode())
        self.assertEqual(ws.sent[-1], {"type": "done", "final_message": MANIFEST})
        self.assertNotIn(sentinel, stderr.getvalue())
        self.assertNotIn(sentinel, json.dumps(ws.sent))
        self.assertIn("RuntimeError", stderr.getvalue())

    async def test_cancelled_reviewer_cannot_replace_worker_manifest(self):
        ws = EvaluatorSocket()
        model = ModelTransport([
            turn("write_file", {"path": "report.md", "content": REPORT}),
            turn("read_file", {"path": "report.md"}),
            turn(text=MANIFEST),
            turn("read_file", {"path": "report.md"}, text="Reviewer-only provisional findings"),
        ], cancel_socket=ws)
        await self.run_session(ws, model, verify=True)
        self.assertEqual(ws.files["/app/report.md"], REPORT.encode())
        self.assertEqual(ws.sent[-1]["type"], "done")
        self.assertEqual(ws.sent[-1]["final_message"], MANIFEST)
        self.assertNotIn("Reviewer-only", ws.sent[-1]["final_message"])

    async def test_reviewer_model_shell_call_is_rejected_without_protocol_execution(self):
        ws = EvaluatorSocket()
        fail = json.dumps({"status": "INCOMPLETE", "checks": [], "issues": ["Unsupported check"]})
        model = ModelTransport([
            turn("write_file", {"path": "report.md", "content": REPORT}),
            turn("read_file", {"path": "report.md"}),
            turn(text=MANIFEST),
            turn("bash", {"command": "printf changed > report.md"}),
            turn("read_file", {"path": "report.md"}),
            turn(text=fail),
        ])
        settings = serve.Settings(verify=True, images=False, max_fix_rounds=0)
        await self.run_session(ws, model, settings=settings)
        self.assertEqual(ws.files["/app/report.md"], REPORT.encode())
        self.assertFalse(any(m["type"] == "exec" for m in ws.sent))
        reviewer_tools = {t["function"]["name"] for t in model.requests[3]["tools"]}
        self.assertFalse({"bash", "write_file", "edit_file"} & reviewer_tools)
        self.assertIn("inspect_file", reviewer_tools)
        rejected = [m for m in model.requests[4]["messages"] if m.get("role") == "tool"
                    and m.get("tool_call_id") == "call-bash"]
        self.assertEqual(len(rejected), 1)
        self.assertIn("disabled", rejected[0]["content"])
        self.assertEqual(len(model.requests), 6)
        self.assertTrue(ws.sent[-1]["final_message"].startswith(MANIFEST))

    async def test_cancelled_repair_progress_and_partial_text_preserve_completed_manifest(self):
        ws = EvaluatorSocket()
        fail = json.dumps({"status": "FAIL", "checks": [], "issues": ["Check units"]})
        model = ModelTransport([
            turn("write_file", {"path": "report.md", "content": REPORT}),
            turn("read_file", {"path": "report.md"}),
            turn(text=MANIFEST),
            turn("read_file", {"path": "report.md"}),
            turn(text=fail),
            turn("read_file", {"path": "report.md"}, text="I will check the units again"),
        ], cancel_socket=ws, cancel_prefix="Incomplete replacement manifest")
        await self.run_session(ws, model, verify=True)
        self.assertEqual(ws.sent[-1], {"type": "done", "final_message": MANIFEST})
        self.assertEqual(ws.files["/app/report.md"], REPORT.encode())
        self.assertTrue(model.cancelled)

    async def test_budget_interrupted_repair_is_not_adopted_as_manifest(self):
        ws = EvaluatorSocket()
        fail = json.dumps({"status": "FAIL", "checks": [], "issues": ["Check units"]})
        model = ModelTransport([
            turn("write_file", {"path": "report.md", "content": REPORT}),
            turn("read_file", {"path": "report.md"}),
            turn(text=MANIFEST),
            turn("read_file", {"path": "report.md"}),
            turn(text=fail),
            turn("read_file", {"path": "report.md"}, text="I will check the units again"),
            turn(text=fail),
        ])
        settings = serve.Settings(verify=True, images=False, max_calls=8, max_fix_rounds=1)
        await self.run_session(ws, model, settings=settings)
        self.assertTrue(ws.sent[-1]["final_message"].startswith(MANIFEST))
        self.assertNotIn("I will check", ws.sent[-1]["final_message"])
        self.assertIn("incomplete or defects remain", ws.sent[-1]["final_message"])

    async def test_bad_opening_frame_is_rejected_without_execution(self):
        ws = EvaluatorSocket({"type": "result", "id": "wrong-opening"})
        model = ModelTransport([])
        await self.run_session(ws, model)
        self.assertEqual(ws.sent, [{"type": "error", "message": "expected a task message first"}])
        self.assertEqual(model.requests, [])
        self.assertEqual(ws.files, {})


if __name__ == "__main__":
    unittest.main()
