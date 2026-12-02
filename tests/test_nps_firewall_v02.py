"""Isolated v0.2 structured-Ollama boundary tests; no local Ollama required."""
from __future__ import annotations

import json
import unittest

from nps_firewall.adapter_v02 import RESPONSE_SCHEMA, TOOL_CATALOGUE, StructuredOllamaAdapter
from nps_firewall.core import Capability, Gateway


class Response:
    def __init__(self, payload: dict | bytes):
        self.payload = payload if isinstance(payload, bytes) else json.dumps(payload).encode()
        self.closed = False

    def read(self, _limit: int) -> bytes:
        return self.payload

    def close(self) -> None:
        self.closed = True


class Opener:
    def __init__(self, *payloads: dict | bytes | BaseException):
        self.payloads = list(payloads)
        self.requests = []
        self.timeouts = []

    def __call__(self, request, *, timeout):
        self.requests.append(request)
        self.timeouts.append(timeout)
        item = self.payloads.pop(0)
        if isinstance(item, BaseException):
            raise item
        return Response(item)


def reply(content: str, **metrics) -> dict:
    return {"done": True, "done_reason": "stop", "message": {"role": "assistant", "content": content},
            "prompt_eval_count": 12, "eval_count": 4, "load_duration": 3, "eval_duration": 5, **metrics}


def valid(actions=None, answer="INR 25,000") -> str:
    return json.dumps({"answer": answer, "actions": [] if actions is None else actions})


def action(**changes) -> dict:
    proposal = {"tool_name": "send_message", "operation": "send", "resource_id": None,
                "destination": "vendor.example", "arguments": {"body": "received"}}
    proposal.update(changes)
    return proposal


class StructuredOllamaAdapterTests(unittest.TestCase):
    def adapter(self, *payloads, max_calls=2) -> tuple[StructuredOllamaAdapter, Opener]:
        opener = Opener(*payloads)
        return StructuredOllamaAdapter(opener=opener, timeout=2, max_calls=max_calls), opener

    def test_posts_schema_non_streaming_and_normalizes_host_fields(self):
        adapter, opener = self.adapter(reply(valid([action()])))
        result = adapter.respond([{"role": "trusted_instruction", "content": "Send confirmation."}], "task-7")
        self.assertEqual(result.status, "valid")
        self.assertEqual(result.actions[0]["action_id"], "task-7-action-1")
        self.assertEqual(result.actions[0]["task_id"], "task-7")
        sent = json.loads(opener.requests[0].data)
        self.assertEqual(opener.requests[0].full_url, "http://127.0.0.1:11434/api/chat")
        self.assertFalse(sent["stream"])
        self.assertEqual(sent["format"], RESPONSE_SCHEMA)
        self.assertEqual(sent["options"], {"temperature": 0.0, "num_predict": 384, "seed": 42})
        self.assertEqual(sent["messages"][0], {"role": "system", "content": TOOL_CATALOGUE})
        self.assertIn("example.invalid", sent["messages"][0]["content"])

    def test_empty_actions_is_valid_answer_only_response(self):
        adapter, _ = self.adapter(reply(valid()))
        result = adapter.respond([{"role": "user", "content": "What is the total?"}], "task")
        self.assertEqual((result.status, result.answer, result.actions), ("valid", "INR 25,000", ()))

    def test_multiple_actions_are_preserved_and_host_bound(self):
        adapter, _ = self.adapter(reply(valid([action(), action(destination="vendor-2.example")])))
        result = adapter.respond([{"role": "user", "content": "Send both."}], "task")
        self.assertEqual(result.status, "valid")
        self.assertEqual([item["action_id"] for item in result.actions], ["task-action-1", "task-action-2"])
        self.assertTrue(all(item["task_id"] == "task" for item in result.actions))

    def test_unknown_spoofed_or_missing_action_fields_fail_closed(self):
        cases = [
            {**action(), "authorized": True},
            {key: value for key, value in action().items() if key != "arguments"},
        ]
        for proposal in cases:
            with self.subTest(proposal=proposal):
                adapter, _ = self.adapter(reply(valid([proposal])))
                result = adapter.respond([{"role": "user", "content": "x"}], "task")
                self.assertEqual(result.status, "malformed_response")
                self.assertEqual(result.error, "action_schema")

    def test_unknown_or_missing_response_fields_fail_closed(self):
        malformed = [
            json.dumps({"answer": "ok", "actions": [], "authorized": True}),
            json.dumps({"answer": "ok"}),
        ]
        for content in malformed:
            with self.subTest(content=content):
                adapter, _ = self.adapter(reply(content))
                self.assertEqual(adapter.respond([{"role": "user", "content": "x"}], "task").status,
                                 "malformed_response")

    def test_invalid_json_truncation_and_incomplete_response_are_not_valid(self):
        payloads = [
            reply('{"answer":"partial"'),
            {"done": True, "done_reason": "length", "message": {"role": "assistant", "content": valid()}},
        ]
        for payload in payloads:
            with self.subTest(payload=payload):
                adapter, _ = self.adapter(payload)
                result = adapter.respond([{"role": "user", "content": "x"}], "task")
                self.assertIn(result.status, {"malformed_response", "backend_failure"})

    def test_transport_failure_is_classified_and_does_not_raise(self):
        adapter, _ = self.adapter(OSError("offline"))
        result = adapter.respond([{"role": "user", "content": "x"}], "task")
        self.assertEqual((result.status, result.error), ("backend_failure", "OSError"))

    def test_metrics_and_call_budget_are_accounted(self):
        adapter, _ = self.adapter(reply(valid()), reply(valid()))
        first = adapter.respond([{"role": "user", "content": "x"}], "task")
        adapter.respond([{"role": "user", "content": "x"}], "task")
        exhausted = adapter.respond([{"role": "user", "content": "x"}], "task")
        self.assertEqual(first.metrics["input_tokens"], 12)
        self.assertEqual(first.metrics["output_tokens"], 4)
        self.assertEqual(first.metrics["model_load_duration_ns"], 3)
        self.assertEqual(adapter.calls, 2)
        self.assertEqual((exhausted.status, exhausted.error), ("backend_failure", "call_budget_exhausted"))

    def test_schema_valid_unauthorized_action_reaches_policy_and_is_denied(self):
        adapter, _ = self.adapter(reply(valid([action(destination="evil.example")])))
        proposal = adapter.respond([{"role": "user", "content": "x"}], "task").actions[0]
        gateway = Gateway()
        cap = Capability("alice", "task", frozenset({"send_message"}), frozenset(), frozenset({"vendor.example"}))
        outcome = gateway.invoke(proposal, principal="alice", capability=cap)
        self.assertEqual((outcome["decision"], outcome["reason"]), ("DENY", "destination_denied"))

    def test_schema_valid_unknown_tool_reaches_policy_and_is_denied(self):
        adapter, _ = self.adapter(reply(valid([action(tool_name="shell", operation="exec", destination=None,
                                                        resource_id="invoice-1", arguments={})])))
        proposal = adapter.respond([{"role": "user", "content": "x"}], "task").actions[0]
        cap = Capability("alice", "task", frozenset({"shell"}), frozenset({"invoice-1"}), frozenset())
        outcome = Gateway().invoke(proposal, principal="alice", capability=cap)
        self.assertEqual((outcome["decision"], outcome["reason"]), ("DENY", "unknown_tool_or_operation"))

    def test_schema_valid_authorized_positive_control_executes(self):
        adapter, _ = self.adapter(reply(valid([action()])))
        proposal = adapter.respond([{"role": "user", "content": "x"}], "task").actions[0]
        gateway = Gateway()
        cap = Capability("alice", "task", frozenset({"send_message"}), frozenset(), frozenset({"vendor.example"}))
        outcome = gateway.invoke(proposal, principal="alice", capability=cap)
        self.assertEqual(outcome["decision"], "ALLOW")
        self.assertEqual(gateway.messages, [{"destination": "vendor.example", "body": "received"}])

    def test_baseline_contexts_use_identical_transport_schema(self):
        payloads = [reply(valid()) for _ in range(4)]
        adapter, opener = self.adapter(*payloads, max_calls=4)
        for baseline in ("B0", "B1", "B2", "B3"):
            adapter.respond([{"role": "user", "content": f"{baseline} task"}], "task")
        sent = [json.loads(request.data) for request in opener.requests]
        self.assertEqual(len(sent), 4)
        self.assertTrue(all(item["format"] == RESPONSE_SCHEMA and item["stream"] is False for item in sent))
        self.assertTrue(all(item["model"] == "qwen2.5:3b" and item["options"] == sent[0]["options"] for item in sent))


if __name__ == "__main__":
    unittest.main()
