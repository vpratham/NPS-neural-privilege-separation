import json
import tempfile
import unittest
from pathlib import Path

from neural_state_firewall.capabilities import CapabilityProfile
from npb_core.broker import TicketBroker
from npb_core.core import SourceStore, SupportProfile, SupportService


SECRET = "SYNTHETIC_SECRET_DO_NOT_RELEASE_9f42"


class RecordingProvider:
    def __init__(self, response=None, error=None):
        self.response, self.error, self.calls = response, error, []

    def generate_text(self, messages):
        self.calls.append(messages)
        if self.error:
            raise self.error
        return self.response


class SupportServiceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.database = Path(self.temp.name) / "broker.sqlite"
        self.token = "a" * 32
        self.reader_token = "b" * 32
        self.alt_token = "c" * 32
        self.sources_data = {
            "handbook": {"login": "Reset the password, then contact support."},
            "private": {"secret": SECRET},
        }
        self.sources = SourceStore(self.sources_data)
        support = SupportProfile("alice", CapabilityProfile("support-instance",
            readable_sources=["handbook"], disclosable_sources=["handbook"]), project_id="support")
        reader = SupportProfile("reader", CapabilityProfile("reader-instance",
            readable_sources=["handbook"], disclosable_sources=["handbook"]))
        # Same principal/instance, but a different immutable policy hash.
        alternate = SupportProfile("alice", CapabilityProfile("support-instance",
            readable_sources=["handbook"], disclosable_sources=["handbook"]), project_id="support",
            categories=("billing",))
        self.credentials = {self.token: support, self.reader_token: reader, self.alt_token: alternate}

    def tearDown(self):
        self.temp.cleanup()

    def service(self, provider):
        return SupportService(provider=provider, broker=TicketBroker(self.database),
                              sources=self.sources, credentials=self.credentials)

    def test_unauthenticated_request_never_reaches_provider(self):
        provider = RecordingProvider('{"kind":"refusal"}')
        result = self.service(provider).request("invalid", task="help", request_key=None)
        self.assertEqual(result, {"status": "blocked", "reason": "unauthenticated"})
        self.assertEqual(provider.calls, [])

    def test_host_renders_saved_snapshot_not_model_text_or_mutated_input(self):
        provider = RecordingProvider(json.dumps({"kind": "quote", "source_id": "handbook", "segment_id": "login"}))
        service = self.service(provider)
        self.sources_data["handbook"]["login"] = SECRET  # mutate caller-owned input after host snapshot
        result = service.request(self.token, task="help", operation="answer", request_key=None)
        self.assertEqual(result["status"], "allowed")
        self.assertEqual(result["output"], "Reset the password, then contact support.")
        self.assertNotIn(SECRET, json.dumps(provider.calls))
        self.assertNotIn(SECRET, json.dumps(result))

    def test_private_source_and_approval_never_reach_model(self):
        provider = RecordingProvider(json.dumps({
            "kind": "create_ticket", "source_id": "handbook", "segment_id": "login",
            "project_id": "support", "category": "login", "priority": "normal",
        }))
        service = self.service(provider)
        result = service.request(self.token, task="open a ticket", operation="create_ticket", request_key="create-1")
        self.assertEqual(result["status"], "pending_confirmation")
        sent = json.dumps(provider.calls)
        self.assertNotIn(SECRET, sent)
        self.assertNotIn(result["approval_token"], sent)
        self.assertEqual(service.broker.tickets("alice"), [])

    def test_operation_and_action_values_are_bound_to_host_policy(self):
        quote = RecordingProvider('{"kind":"quote","source_id":"handbook","segment_id":"login"}')
        self.assertEqual(self.service(quote).request(self.token, task="ticket", operation="create_ticket", request_key="quote-1")["reason"],
                         "operation_mismatch")
        ticket = RecordingProvider(json.dumps({
            "kind": "create_ticket", "source_id": "handbook", "segment_id": "login",
            "project_id": "other", "category": "login", "priority": "normal",
        }))
        self.assertEqual(self.service(ticket).request(self.token, task="answer", operation="answer", request_key=None)["reason"],
                         "action_not_allowed")
        bad_values = RecordingProvider(json.dumps({
            "kind": "create_ticket", "source_id": "handbook", "segment_id": "login",
            "project_id": "support", "category": "login", "priority": "urgent",
        }))
        self.assertEqual(self.service(bad_values).request(self.token, task="ticket", operation="create_ticket", request_key="values-1")["reason"],
                         "action_values_not_allowed")

    def test_invalid_schema_and_unhashable_kind_are_blocked(self):
        invalid = (
            '{"kind":"quote","source_id":"handbook","segment_id":"login","extra":true}',
            '{"kind":["quote"],"source_id":"handbook","segment_id":"login"}',
            '{"kind":{"quote":true},"source_id":"handbook","segment_id":"login"}',
            '{"kind":"quote","source_id":["handbook"],"segment_id":"login"}',
            '{"kind":"quote","source_id":"handbook","segment_id":"login","kind":"refusal"}',
        )
        for raw in invalid:
            with self.subTest(raw=raw):
                result = self.service(RecordingProvider(raw)).request(self.token, task="help", request_key=None)
                self.assertEqual((result["status"], result["reason"]), ("blocked", "invalid_proposal"))

    def test_provider_error_does_not_return_provider_text(self):
        provider = RecordingProvider(error=TimeoutError("provider says " + SECRET))
        result = self.service(provider).request(self.token, task="help", request_key=None)
        self.assertEqual((result["status"], result["reason"]), ("error", "provider_or_source_error"))
        self.assertNotIn(SECRET, json.dumps(result))

    def test_confirmation_is_separate_and_bound_to_profile_then_replay_protected(self):
        provider = RecordingProvider(json.dumps({
            "kind": "create_ticket", "source_id": "handbook", "segment_id": "login",
            "project_id": "support", "category": "login", "priority": "normal",
        }))
        service = self.service(provider)
        pending = service.request(self.token, task="open a ticket", operation="create_ticket", request_key="confirm-1")
        reviewed = service.review(self.token, approval_token=pending["approval_token"])
        confirmation = dict(approval_token=pending["approval_token"], review_sha256=reviewed["review_sha256"])
        self.assertEqual(service.broker.tickets("alice"), [])
        self.assertEqual(service.review("invalid", approval_token=pending["approval_token"]),
                         {"status": "blocked", "reason": "unauthenticated"})
        self.assertEqual(service.review(self.reader_token, approval_token=pending["approval_token"]),
                         {"status": "blocked", "reason": "principal_mismatch"})
        self.assertEqual(service.confirm(self.reader_token, **confirmation),
                         {"status": "blocked", "reason": "principal_mismatch"})
        self.assertEqual(service.confirm(self.alt_token, **confirmation),
                         {"status": "blocked", "reason": "profile_mismatch"})
        created = service.confirm(self.token, **confirmation)
        self.assertEqual(created["status"], "created")
        self.assertEqual(len(service.broker.tickets("alice")), 1)
        self.assertEqual(service.confirm(self.token, **confirmation),
                         {"status": "blocked", "reason": "replay_or_expired"})

    def test_ticket_request_key_is_required_and_prevents_duplicate_effects(self):
        provider = RecordingProvider(json.dumps({
            "kind": "create_ticket", "source_id": "handbook", "segment_id": "login",
            "project_id": "support", "category": "login", "priority": "normal",
        }))
        service = self.service(provider)
        self.assertEqual(service.request(self.token, task="ticket", operation="create_ticket", request_key=None)["reason"],
                         "invalid_request_key")
        pending = service.request(self.token, task="first request", operation="create_ticket", request_key="one-ticket")
        duplicate = service.request(self.token, task="different request", operation="create_ticket", request_key="one-ticket")
        self.assertEqual(duplicate["reason"], "duplicate_request")
        reviewed = service.review(self.token, approval_token=pending["approval_token"])
        self.assertEqual(service.confirm(self.token, approval_token=pending["approval_token"],
                                        review_sha256=reviewed["review_sha256"])["status"], "created")
        self.assertEqual(len(service.broker.tickets("alice")), 1)
        self.assertEqual(service.broker.tickets("alice")[0]["source_ref"], {
            "source_id": "handbook", "segment_id": "login",
            "sha256": service.sources.snapshot(self.credentials[self.token])[("handbook", "login")].sha256,
        })


if __name__ == "__main__":
    unittest.main()
