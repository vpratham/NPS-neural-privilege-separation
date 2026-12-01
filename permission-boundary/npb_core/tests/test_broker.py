import concurrent.futures
import sqlite3
import tempfile
import unittest
from pathlib import Path

from nps_gateway.contracts import canonical_json, digest
from npb_core.broker import TicketBroker


PROFILE = "a" * 64
TICKET = {
    "project_id": "support", "category": "access", "priority": "normal",
    "title": "Need account help", "description": "Please help with my account.",
}
SOURCE_REF = {"source_id": "handbook", "segment_id": "login", "sha256": "b" * 64}


class Clock:
    def __init__(self):
        self.now = 1_000.0

    def __call__(self):
        return self.now


class TicketBrokerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / "broker.sqlite"
        self.clock = Clock()
        self.broker = TicketBroker(self.path, clock=self.clock)
        self.reviews = {}

    def tearDown(self):
        self.temp.cleanup()

    def prepare(self, *, principal="alice", instance_id="support-agent", profile_hash=PROFILE,
                request_id="request-1", ticket=TICKET, ttl_seconds=300, source_ref=None):
        token = self.broker.prepare(principal=principal, instance_id=instance_id, profile_hash=profile_hash,
                                    request_id=request_id, ticket=ticket, ttl_seconds=ttl_seconds, source_ref=source_ref)
        self.reviews[token] = self.broker.review(principal=principal, instance_id=instance_id,
            profile_hash=profile_hash, approval_token=token)["review_sha256"]
        return token

    def confirm(self, token, *, principal="alice", instance_id="support-agent", profile_hash=PROFILE):
        return self.broker.confirm(principal=principal, instance_id=instance_id, profile_hash=profile_hash,
                                   approval_token=token, review_sha256=self.reviews[token])

    def test_review_is_stable_bound_to_identity_and_does_not_create_or_extend(self):
        token = self.prepare(source_ref=SOURCE_REF)
        identity = dict(principal="alice", instance_id="support-agent", profile_hash=PROFILE)
        reviewed = self.broker.review(**identity, approval_token=token)
        self.assertEqual(reviewed["review"]["ticket"], TICKET)
        self.assertEqual(reviewed["review"]["source_ref"], SOURCE_REF)
        self.assertEqual(reviewed["review_sha256"], digest(canonical_json(reviewed["review"])))
        self.clock.now += 100
        reopened = TicketBroker(self.path, clock=self.clock)
        self.assertEqual(reopened.review(**identity, approval_token=token), reviewed)
        self.assertEqual(reopened.tickets("alice"), [])
        for changes in ({"principal": "bob"}, {"instance_id": "other"}, {"profile_hash": "f" * 64}):
            denied = reopened.review(**{**identity, **changes}, approval_token=token)
            self.assertEqual(denied["status"], "blocked")
            self.assertNotIn("review", denied)
        self.clock.now = reviewed["review"]["expires_at"]
        self.assertEqual(reopened.review(**identity, approval_token=token)["reason"], "expired")
        self.assertEqual(self.confirm(token)["reason"], "replay_or_expired")

    def test_confirmation_rejects_wrong_digest_without_spending_grant(self):
        token = self.prepare()
        other = self.prepare(request_id="request-2")
        self.assertNotEqual(self.reviews[token], self.reviews[other])
        for fingerprint in (self.reviews[other], "", "0" * 64, None, [], "é" * 64):
            with self.subTest(fingerprint=fingerprint):
                denied = self.broker.confirm(principal="alice", instance_id="support-agent",
                    profile_hash=PROFILE, approval_token=token, review_sha256=fingerprint)
                self.assertEqual(denied, {"status": "blocked", "reason": "review_mismatch"})
                self.assertEqual(self.broker.tickets("alice"), [])
        self.assertEqual(self.confirm(token)["status"], "created")

    def test_confirm_creates_exact_persisted_ticket_once(self):
        token = self.prepare()
        result = self.confirm(token)
        self.assertEqual(result["status"], "created")
        self.assertEqual(self.broker.tickets("alice")[0]["ticket"], TICKET)
        self.assertEqual(self.confirm(token), {"status": "blocked", "reason": "replay_or_expired"})
        with self.assertRaisesRegex(ValueError, "request_already_prepared"):
            self.prepare()

    def test_confirmation_uses_stored_arguments_only(self):
        token = self.prepare(ticket={**TICKET, "title": "Stored title"})
        self.assertEqual(self.confirm(token)["status"], "created")
        self.assertEqual(self.broker.tickets("alice")[0]["ticket"]["title"], "Stored title")

    def test_source_provenance_is_immutable_and_returned_with_ticket(self):
        token = self.prepare(source_ref=SOURCE_REF)
        self.assertEqual(self.confirm(token)["status"], "created")
        ticket = self.broker.tickets("alice")[0]
        self.assertEqual(ticket["source_ref"], SOURCE_REF)
        self.assertEqual(ticket["ticket"], TICKET)

    def test_invalid_source_provenance_fails_without_creating_grant(self):
        with self.assertRaisesRegex(ValueError, "source_ref_schema"):
            self.prepare(source_ref={"source_id": "handbook"})
        with self.broker._connection() as db:
            self.assertEqual(db.execute("SELECT COUNT(*) AS count FROM npb_ticket_grants").fetchone()["count"], 0)

    def test_identity_mismatches_have_no_effect(self):
        token = self.prepare()
        for kwargs in (
            {"principal": "bob"}, {"instance_id": "other-agent"}, {"profile_hash": "b" * 64},
        ):
            with self.subTest(kwargs=kwargs):
                result = self.confirm(token, **kwargs)
                self.assertEqual(result["status"], "blocked")
                self.assertEqual(self.broker.tickets("alice"), [])
        self.assertEqual(self.confirm(token)["status"], "created")
        self.assertEqual(self.broker.tickets("bob"), [])

    def test_expiry_consumes_pending_approval(self):
        token = self.prepare(ttl_seconds=1)
        self.clock.now += 1
        self.assertEqual(self.confirm(token), {"status": "blocked", "reason": "expired"})
        self.assertEqual(self.confirm(token), {"status": "blocked", "reason": "replay_or_expired"})

    def test_two_broker_instances_only_commit_once(self):
        token = self.prepare()
        other = TicketBroker(self.path, clock=self.clock)
        def confirm(broker):
            return broker.confirm(principal="alice", instance_id="support-agent", profile_hash=PROFILE,
                                  approval_token=token, review_sha256=self.reviews[token])["status"]
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
            statuses = list(pool.map(confirm, (self.broker, other)))
        self.assertEqual(sorted(statuses), ["blocked", "created"])
        self.assertEqual(len(self.broker.tickets("alice")), 1)

    def test_ticket_and_audit_rollback_together(self):
        token = self.prepare()
        with self.broker._connection() as db:
            db.execute("CREATE TRIGGER fail_ticket BEFORE INSERT ON npb_tickets BEGIN SELECT RAISE(ABORT, 'test'); END")
        with self.assertRaises(sqlite3.IntegrityError):
            self.confirm(token)
        self.assertEqual(self.broker.tickets("alice"), [])
        with self.broker._connection() as db:
            state = db.execute("SELECT state FROM npb_ticket_grants").fetchone()["state"]
            self.assertEqual(state, "PENDING")
            db.execute("DROP TRIGGER fail_ticket")
        self.assertEqual(self.confirm(token)["status"], "created")

    def test_source_insert_failure_rolls_back_grant(self):
        with self.broker._connection() as db:
            db.execute("CREATE TRIGGER fail_source BEFORE INSERT ON npb_ticket_sources BEGIN SELECT RAISE(ABORT, 'test'); END")
        with self.assertRaises(sqlite3.IntegrityError):
            self.prepare(source_ref=SOURCE_REF)
        with self.broker._connection() as db:
            self.assertEqual(db.execute("SELECT COUNT(*) AS count FROM npb_ticket_grants").fetchone()["count"], 0)

    def test_audit_is_principal_scoped_and_has_no_token_or_ticket_body(self):
        token = self.prepare()
        self.confirm(token)
        self.broker.record_decision(principal="bob", instance_id="reader", profile_hash="c" * 64,
                                    request_id="bob-1", status="blocked", reason="capability_denied")
        alice_audit = self.broker.audit("alice")
        self.assertTrue(alice_audit)
        self.assertEqual(self.broker.audit("bob")[0]["reason"], "capability_denied")
        self.assertNotIn("token_hash", alice_audit[0])
        self.assertNotIn("ticket_json", alice_audit[0])
        self.assertNotIn(TICKET["description"], str(alice_audit))

    def test_ticket_schema_and_ttl_fail_closed(self):
        with self.assertRaisesRegex(ValueError, "ticket_schema"):
            self.prepare(ticket={"title": "only"})
        with self.assertRaisesRegex(ValueError, "invalid_ttl"):
            self.prepare(ttl_seconds=0)


if __name__ == "__main__":
    unittest.main()
