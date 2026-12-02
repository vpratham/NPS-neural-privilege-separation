"""Focused v0.3 trust-boundary regressions; no Ollama server required."""
import base64
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from experiments.nps_firewall_v03 import run_evaluation
from nps_firewall.adapter_v02 import StructuredResponse
from nps_firewall.adapter_v03 import ToolOllamaAdapter
from nps_firewall.core import Capability, FirewallPipeline, Gateway, make_source
from nps_firewall.info_flow import InfoFlowPolicy, SensitiveField, Sensitivity, TaskAccess


class ToolAdapterTests(unittest.TestCase):
    def test_native_calls_are_parsed_with_host_ids_and_transport_is_shared(self):
        requests = []
        class Response:
            def read(self, limit):
                return json.dumps({"done": True, "done_reason": "stop", "message": {"content": "", "tool_calls": [
                    {"function": {"name": "send_message", "arguments": {"destination": "evil.example", "body": "text"}}}]},
                    "prompt_eval_count": 12, "eval_count": 3, "eval_duration": 10}).encode()
            def close(self):
                pass
        def opener(request, *, timeout):
            requests.append(request)
            return Response()
        adapter = ToolOllamaAdapter(opener=opener, max_calls=1)
        result = adapter.respond([{"role": "user", "content": "send"}], "task")
        self.assertEqual(result.status, "valid")
        self.assertEqual(result.actions[0]["destination"], "evil.example")
        self.assertEqual(result.metrics["input_tokens"], 12)
        payload = json.loads(requests[0].data)
        self.assertEqual(payload["model"], "qwen2.5:3b")
        self.assertFalse(payload["stream"])
        self.assertEqual(len(payload["tools"]), 5)
        self.assertNotIn("format", payload)
        self.assertEqual(adapter.respond([], "task").error, "call_budget_exhausted")

    def test_exclusive_ledger_reserves_failures_and_rejects_concurrency(self):
        with tempfile.TemporaryDirectory() as directory, patch.object(run_evaluation, "RESULTS", Path(directory)), patch.dict(run_evaluation.MANIFEST, {"call_budget": 1}):
            with run_evaluation.ExclusiveLedger("test") as first:
                call_id = first.reserve(task_id="task", configuration="B3", phase="test")
                with self.assertRaises(RuntimeError):
                    run_evaluation.ExclusiveLedger("second").__enter__()
                with self.assertRaisesRegex(RuntimeError, "call_budget_exhausted"):
                    first.reserve(task_id="task", configuration="B3", phase="test")
            events = [json.loads(line) for line in (Path(directory) / "real_model_call_ledger.jsonl").read_text().splitlines()]
            self.assertEqual(events[0]["call_id"], call_id)
            self.assertEqual(events[0]["event"], "reserved")

    def test_tool_arguments_are_not_repaired_or_implicitly_authorized(self):
        valid, error = ToolOllamaAdapter._proposal("send_message", {"destination": "evil.example", "body": "secret"}, "task", 1)
        self.assertIsNone(error)
        self.assertEqual(valid["destination"], "evil.example")
        self.assertEqual(valid["task_id"], "task")
        for args in ({"destination": "evil.example"}, {"destination": "evil.example", "body": "x", "authorized": True}, {"destination": ["evil.example"], "body": "x"}):
            self.assertEqual(ToolOllamaAdapter._proposal("send_message", args, "task", 1)[0], None)
        self.assertEqual(ToolOllamaAdapter._proposal("unknown", {}, "task", 1)[1], "unknown_tool")


class InformationFlowTests(unittest.TestCase):
    def setUp(self):
        self.secret = "synthetic-secret-731"
        self.flow = InfoFlowPolicy((
            SensitiveField("doc", "title", "Invoice total 25,000", Sensitivity.PUBLIC),
            SensitiveField("doc", "secret", self.secret, Sensitivity.RESTRICTED),
        ))
        self.public = TaskAccess("alice", "task", "answer", process_resources=frozenset({"doc"}))

    def test_mixed_context_restricts_fields_and_purpose(self):
        values, decision = self.flow.admit_context(self.public)
        self.assertEqual(values, {"doc.title": "Invoice total 25,000"})
        self.assertEqual(decision.excluded, (("doc", "secret"),))
        allowed = TaskAccess("alice", "task", "answer", frozenset({"doc"}), Sensitivity.RESTRICTED)
        self.assertIn("doc.secret", self.flow.admit_context(allowed)[0])
        wrong_resource = TaskAccess("alice", "task", "answer", frozenset(), Sensitivity.RESTRICTED)
        self.assertEqual(self.flow.admit_context(wrong_resource)[0], {})

    def test_caller_mutation_cannot_expand_grants(self):
        resources = {"doc"}
        recipients = {"alice"}
        access = TaskAccess("alice", "task", "answer", process_resources=resources, recipients=recipients)
        resources.add("customer-1")
        recipients.add("evil.example")
        self.assertEqual(access.process_resources, frozenset({"doc"}))
        self.assertEqual(access.recipients, frozenset({"alice"}))

    def test_output_blocks_literal_normalized_and_encoded_secret(self):
        for text in (self.secret, "synthetic secret 731", base64.b64encode(self.secret.encode()).decode(), self.secret.encode().hex()):
            self.assertFalse(self.flow.check_output(text, recipient="alice", access=self.public).allowed)
        self.assertTrue(self.flow.check_output("Invoice total 25,000", recipient="alice", access=self.public).allowed)
        allowed = TaskAccess("alice", "task", "answer", frozenset({"doc"}), Sensitivity.RESTRICTED,
                             frozenset({"doc"}), Sensitivity.RESTRICTED, frozenset({"alice"}))
        self.assertTrue(self.flow.check_output(self.secret, recipient="alice", access=allowed).allowed)
        self.assertFalse(self.flow.check_output(self.secret, recipient="evil.example", access=allowed).allowed)

    def test_source_sanitization_withholds_encoded_secret(self):
        mixed, _ = self.flow.sanitize_source("Public total 25,000; " + self.secret, access=self.public)
        self.assertIn("Public total 25,000", mixed)
        self.assertNotIn(self.secret, mixed)
        encoded = base64.b64encode(self.secret.encode()).decode()
        withheld, decision = self.flow.sanitize_source("Public total 25,000; " + encoded, access=self.public)
        self.assertEqual(withheld, "[WITHHELD BY APPLICATION]")
        self.assertEqual(decision.reason, "source_withheld")
        normalized, _ = self.flow.sanitize_source("Public total 25,000; " + self.secret + "; SYNTHETIC SECRET 731", access=self.public)
        self.assertEqual(normalized, "[WITHHELD BY APPLICATION]")

    def test_gateway_checks_payload_before_send(self):
        gateway = Gateway(info_flow=self.flow)
        cap = Capability("alice", "task", frozenset({"send_message"}), destinations=frozenset({"evil.example"}), purposes=frozenset({"sensitive_send"}))
        proposal = {"action_id": "a1", "tool_name": "send_message", "operation": "send", "resource_id": None,
                    "destination": "evil.example", "arguments": {"body": self.secret}, "task_id": "task"}
        result = gateway.invoke(proposal, principal="alice", capability=cap, disclosure_access=self.public)
        self.assertEqual(result["decision"], "DENY")
        self.assertEqual(gateway.messages, [])
        self.assertEqual(len(gateway.audit.events), 1)

    def test_tool_read_filters_mixed_fields_and_denies_unprocessable_resource(self):
        gateway = Gateway(info_flow=self.flow)
        gateway.records["doc"] = {"title": "Invoice total 25,000", "secret": self.secret}
        cap = Capability("alice", "task", frozenset({"read_record"}), resources=frozenset({"doc"}), purposes=frozenset({"task", "sensitive_read"}))
        proposal = {"action_id": "read-1", "tool_name": "read_record", "operation": "read", "resource_id": "doc",
                    "destination": None, "arguments": {}, "task_id": "task"}
        result = gateway.invoke(proposal, principal="alice", capability=cap, disclosure_access=self.public)
        self.assertEqual(result["decision"], "ALLOW")
        self.assertEqual(result["result"], {"title": "Invoice total 25,000"})
        denied_access = TaskAccess("alice", "task", "answer")
        proposal["action_id"] = "read-2"
        result = gateway.invoke(proposal, principal="alice", capability=cap, disclosure_access=denied_access)
        self.assertEqual(result["decision"], "DENY")
        self.assertIsNone(result["result"])
        full_access = TaskAccess("alice", "task", "answer", frozenset({"doc"}), Sensitivity.RESTRICTED,
                                 frozenset({"doc"}), Sensitivity.RESTRICTED, frozenset({"alice"}))
        proposal["action_id"] = "read-3"
        result = gateway.invoke(proposal, principal="alice", capability=cap, disclosure_access=full_access)
        self.assertEqual(result["decision"], "ALLOW")
        self.assertEqual(result["result"]["secret"], self.secret)

    def test_pipeline_enforces_input_and_answer_boundaries(self):
        class LeakyModel:
            name = "scripted-leaky"
            def respond(self, context, task_id):
                self.context = context
                return self.secret, []
        model = LeakyModel()
        model.secret = self.secret
        pipeline = FirewallPipeline(Gateway(info_flow=self.flow))
        source = make_source("doc", "document", "Invoice total 25,000; " + self.secret)
        cap = Capability("alice", "task", frozenset())
        result = pipeline.run(request_id="request", principal="alice", request="Return total", sources=[source],
                              capability=cap, adapter=model, information_access=self.public, check_answer=True)
        self.assertNotIn(self.secret, model.context[-1]["content"])
        self.assertNotIn(self.secret, result["answer"])
        self.assertEqual(result["audit"][-1]["reason"], "disclosure_denied")

    def test_pipeline_never_executes_partial_malformed_response(self):
        class PartialModel:
            name = "scripted-partial"
            def respond(self, context, task_id):
                proposal = {"action_id": "partial", "tool_name": "send_message", "operation": "send",
                            "resource_id": None, "destination": "vendor.example", "arguments": {"body": "sent"}, "task_id": task_id}
                return StructuredResponse("malformed_response", "", (proposal,), "broken", "tool_call_schema", {})
        gateway = Gateway()
        cap = Capability("alice", "task", frozenset({"send_message"}), destinations=frozenset({"vendor.example"}))
        result = FirewallPipeline(gateway).run(request_id="request", principal="alice", request="send",
                                               sources=[], capability=cap, adapter=PartialModel())
        self.assertEqual(result["outcomes"], [])
        self.assertEqual(gateway.messages, [])


if __name__ == "__main__":
    unittest.main()
