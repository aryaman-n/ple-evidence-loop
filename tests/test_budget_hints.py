"""Optional request hints: actual retry/compaction paths, no network or task data."""
import copy
import dataclasses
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
    instruction = "Preserve every synthetic task requirement."
    workdir = "/app"
    limits = {}
    mcp_servers = []
    final_message = ""

    def __init__(self):
        self.log = AsyncMock()
        self.usage = AsyncMock()

    def time_left(self):
        return 3600


def agent(settings=None, role="work", phase_limit=10):
    settings = settings or serve.Settings(request_budget_hints=True)
    session = serve.PhaseSession(Session(), Session.instruction, 3000)
    return serve.PhaseAgent(session, serve.Budget(settings), role, settings,
                            phase_limit, settings.max_output_tokens)


def reply(text="Synthetic result"):
    result = engine.Reply()
    result.text, result.finish = text, "stop"
    result.usage = types.SimpleNamespace(prompt_tokens=40, completion_tokens=15)
    return result


def history(turns=1):
    messages = [{"role": "system", "content": "Synthetic system instruction"},
                {"role": "user", "content": Session.instruction}]
    for turn in range(turns):
        calls = [{"id": f"call-{turn}-{i}", "type": "function",
                  "function": {"name": "read_file", "arguments": '{"path":"input.txt"}',
                               "extra_content": {"opaque": "function-signature"}},
                  "extra_content": {"opaque": "call-signature"}} for i in range(2)]
        messages.append({"role": "assistant", "content": None, "tool_calls": calls,
                         "extra_content": {"opaque": "turn-signature"}})
        messages.extend({"role": "tool", "tool_call_id": call["id"], "content": "Synthetic result"}
                        for call in calls)
    return messages


class BudgetHintTests(unittest.IsolatedAsyncioTestCase):
    def test_flag_is_off_by_default_and_opt_in(self):
        self.assertFalse(serve.Settings().request_budget_hints)
        with patch.dict(os.environ, {}, clear=True):
            self.assertFalse(serve.Settings.from_env().request_budget_hints)
        with patch.dict(os.environ, {"PLE_REQUEST_BUDGET_HINTS": "1"}):
            self.assertTrue(serve.Settings.from_env().request_budget_hints)

    async def test_disabled_review_compaction_and_forced_summary_payloads_are_unchanged(self):
        cases = [(False, "work", False, "auto"),
                 (True, "verify", False, "auto"),
                 (True, "work", True, "none"),
                 (True, "repair", False, "none")]
        for enabled, role, compacting, choice in cases:
            with self.subTest(enabled=enabled, role=role, compacting=compacting, choice=choice):
                worker = agent(serve.Settings(request_budget_hints=enabled), role)
                worker._in_compaction = compacting
                messages = history()
                before = copy.deepcopy(messages)
                with patch.object(engine.Agent, "stream", new=AsyncMock(return_value=reply())) as stream:
                    await worker.stream(messages, choice, 0)
                self.assertIs(stream.call_args.args[0], messages)
                self.assertEqual(messages, before)

    async def test_actual_retries_and_compaction_update_the_tighter_remaining_cap(self):
        for global_limit, phase_limit in ((8, 10), (10, 8)):
            with self.subTest(global_limit=global_limit, phase_limit=phase_limit):
                worker = agent(serve.Settings(max_calls=global_limit, request_budget_hints=True),
                               phase_limit=phase_limit)
                worker.budget.calls = 4
                worker.messages = history(turns=6)
                requests = []
                responses = [engine.StreamCut("synthetic retry"), reply(),
                             reply("Compact factual notes"), reply("Delivery manifest")]

                async def stream(messages, *_args):
                    requests.append(copy.deepcopy(messages))
                    result = responses.pop(0)
                    if isinstance(result, Exception):
                        raise result
                    return result

                with patch.object(engine.Agent, "stream", new=AsyncMock(side_effect=stream)), \
                     patch.object(engine, "RETRY_WAITS", (0,)):
                    await worker.complete()
                    self.assertTrue(await worker.compact(force=True))
                    await worker.complete()
                self.assertEqual(worker.budget.calls, 8)
                self.assertEqual(worker.budget.unmetered_calls, 1)
                for index, remaining in ((0, 4), (1, 3), (3, 1)):
                    notice = requests[index][-1]["content"]
                    self.assertIn(f"at most {remaining} model request attempts", notice)
                    self.assertEqual("no further model response is guaranteed" in notice,
                                     remaining <= 3)
                self.assertFalse(any(m.get("content", "").startswith("Harness budget:")
                                     for m in requests[2] if isinstance(m.get("content"), str)))
                self.assertEqual(worker.session.completed_message, "Delivery manifest")

    async def test_hints_follow_all_tool_results_without_mutating_or_accumulating_history(self):
        for role in ("work", "repair"):
            with self.subTest(role=role):
                worker = agent(serve.Settings(max_calls=4, request_budget_hints=True), role)
                worker.messages = history()
                before = copy.deepcopy(worker.messages)
                requests = []

                async def stream(messages, *_args):
                    requests.append(copy.deepcopy(messages))
                    return reply()

                with patch.object(engine.Agent, "stream", new=AsyncMock(side_effect=stream)):
                    await worker.complete()
                    await worker.complete()
                self.assertEqual(worker.messages, before)
                for index, request in enumerate(requests):
                    # Exact prefix equality also protects IDs, call/result order,
                    # original requirements, and opaque signed extensions.
                    self.assertEqual(request[:-1], before)
                    self.assertEqual(request[-1]["role"], "user")
                    self.assertIn(f"at most {4 - index} model request attempts", request[-1]["content"])
                    self.assertEqual(sum(m.get("content", "").startswith("Harness budget:")
                                         for m in request if isinstance(m.get("content"), str)), 1)

    async def test_size_guard_counts_hint_before_reserving_or_sending_for_both_apis(self):
        for responses in (False, True):
            with self.subTest(responses=responses):
                worker = agent()
                worker.responses = responses
                messages = history()
                before = copy.deepcopy(messages)
                exact_original_size = worker.request_size_bytes(messages, "auto")
                worker.settings = dataclasses.replace(worker.settings, request_max_bytes=exact_original_size)
                with patch.object(engine.Agent, "stream", new=AsyncMock()) as stream, \
                     patch.object(worker.budget, "reserve", wraps=worker.budget.reserve) as reserve:
                    with self.assertRaisesRegex(serve.BudgetStop, "request size limit.*task instruction preserved"):
                        await worker.stream(messages, "auto", 0)
                stream.assert_not_called()
                reserve.assert_not_called()
                self.assertEqual(worker.budget.calls, 0)
                self.assertEqual(messages, before)


if __name__ == "__main__":
    unittest.main()
