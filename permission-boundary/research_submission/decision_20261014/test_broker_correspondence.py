"""Implementation traces for the frozen NPB-Core broker baseline.

These tests exercise selected concrete counterparts of the finite TLA+ model.
They are deliberately not a refinement proof or a replacement for TLC.
"""

from __future__ import annotations

import concurrent.futures
import hashlib
import importlib
import json
import sqlite3
import sys
import tempfile
import threading
import unittest
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
BASELINE = ROOT / "research_submission/baselines/npb-core-20261013"
SOURCE_ZIP = BASELINE / "source.zip"
SOURCE_MANIFEST = BASELINE / "source_manifest.json"
FREEZE = BASELINE / "freeze.json"
PROFILE = "a" * 64
IDENTITY = {"principal": "alice", "instance_id": "support-agent", "profile_hash": PROFILE}
TICKET = {
    "project_id": "support", "category": "access", "priority": "normal",
    "title": "Need account help", "description": "Please help with my account.",
}


class Clock:
    def __init__(self):
        self.now = 1_000.0

    def __call__(self):
        return self.now


class FrozenBrokerCorrespondenceTests(unittest.TestCase):
    """Run against extracted, hash-checked frozen source rather than the worktree."""

    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.source_root = Path(cls.temp.name)
        freeze = json.loads(FREEZE.read_text())["artifact_sha256"]
        for artifact in ("source.zip", "source_manifest.json"):
            actual = hashlib.sha256((BASELINE / artifact).read_bytes()).hexdigest()
            if actual != freeze[artifact]:
                raise AssertionError(f"frozen baseline artifact mismatch: {artifact}")
        manifest = json.loads(SOURCE_MANIFEST.read_text())
        with zipfile.ZipFile(SOURCE_ZIP) as archive:
            archive.extractall(cls.source_root)
        for relative, expected in manifest.items():
            actual = hashlib.sha256((cls.source_root / relative).read_bytes()).hexdigest()
            if actual != expected:
                raise AssertionError(f"frozen source mismatch: {relative}")
        sys.path[:0] = [str(cls.source_root), str(cls.source_root / "permission-boundary")]
        for name in tuple(sys.modules):
            if name == "nps_gateway" or name.startswith("nps_gateway.") or name == "npb_core" or name.startswith("npb_core."):
                del sys.modules[name]
        cls.contracts = importlib.import_module("nps_gateway.contracts")
        broker_module = importlib.import_module("npb_core.broker")
        if not str(Path(broker_module.__file__).resolve()).startswith(str(cls.source_root.resolve())):
            raise AssertionError(f"broker was not imported from the frozen source archive: {broker_module.__file__}")
        cls.TicketBroker = broker_module.TicketBroker

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / "broker.sqlite"
        self.clock = Clock()
        self.broker = self.TicketBroker(self.path, clock=self.clock)

    def tearDown(self):
        self.temp.cleanup()

    def prepare(self, *, request_id="request-1", ticket=TICKET):
        return self.broker.prepare(**IDENTITY, request_id=request_id, ticket=ticket)

    def fingerprint(self, broker, token):
        with broker._connection() as db:
            grant = db.execute("SELECT * FROM npb_ticket_grants WHERE token_hash=?",
                               (self.contracts.digest(token),)).fetchone()
            return self.contracts.digest(self.contracts.canonical_json(broker._review(db, grant)))

    def confirm(self, broker, token):
        return broker.confirm(**IDENTITY, approval_token=token,
                              review_sha256=self.fingerprint(broker, token))

    def test_all_nonempty_identity_substitutions_cannot_commit(self):
        """Concrete counterpart of the model's identity binding, including combinations."""
        token = self.prepare()
        wrong = {"principal": "bob", "instance_id": "other-agent", "profile_hash": "b" * 64}
        fields = tuple(wrong)
        for mask in range(1, 1 << len(fields)):
            supplied = {field: wrong[field] if mask & (1 << index) else IDENTITY[field]
                        for index, field in enumerate(fields)}
            with self.subTest(supplied=supplied):
                result = self.broker.confirm(**supplied, approval_token=token,
                                             review_sha256=self.fingerprint(self.broker, token))
                self.assertEqual(result["status"], "blocked")
                self.assertEqual(self.broker.tickets("alice"), [])
        self.assertEqual(self.confirm(self.broker, token)["status"], "created")

    def test_synchronized_concurrent_consumption_commits_one_effect(self):
        token = self.prepare()
        fingerprint = self.fingerprint(self.broker, token)
        barrier = threading.Barrier(6, timeout=10)

        def consume(_):
            broker = self.TicketBroker(self.path, clock=self.clock)
            barrier.wait()
            return broker.confirm(**IDENTITY, approval_token=token, review_sha256=fingerprint)["status"]

        with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
            statuses = list(pool.map(consume, range(6)))
        self.assertEqual(statuses.count("created"), 1)
        self.assertEqual(statuses.count("blocked"), 5)
        self.assertEqual(len(self.broker.tickets("alice")), 1)

    def test_synchronized_distinct_grants_commit_distinct_effects(self):
        first = self.prepare(request_id="request-1")
        second_ticket = {**TICKET, "title": "Different request"}
        second = self.prepare(request_id="request-2", ticket=second_ticket)
        tokens = (first, second)
        fingerprints = {token: self.fingerprint(self.broker, token) for token in tokens}
        barrier = threading.Barrier(2, timeout=10)

        def consume(token):
            broker = self.TicketBroker(self.path, clock=self.clock)
            barrier.wait()
            return broker.confirm(**IDENTITY, approval_token=token,
                                  review_sha256=fingerprints[token])["status"]

        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
            self.assertEqual(sorted(pool.map(consume, tokens)), ["created", "created"])
        tickets = self.broker.tickets("alice")
        self.assertEqual({ticket["request_id"] for ticket in tickets}, {"request-1", "request-2"})

    def test_created_audit_failure_rolls_back_ticket_and_grant_transition(self):
        token = self.prepare()
        with self.broker._connection() as db:
            db.execute("""CREATE TRIGGER fail_created_audit BEFORE INSERT ON npb_audit
                          WHEN NEW.status = 'created' BEGIN SELECT RAISE(ABORT, 'test'); END""")
        with self.assertRaises(sqlite3.IntegrityError):
            self.confirm(self.broker, token)
        self.assertEqual(self.broker.tickets("alice"), [])
        with self.broker._connection() as db:
            state = db.execute("SELECT state, ticket_id FROM npb_ticket_grants").fetchone()
            self.assertEqual((state["state"], state["ticket_id"]), ("PENDING", None))
            db.execute("DROP TRIGGER fail_created_audit")
        self.assertEqual(self.confirm(self.broker, token)["status"], "created")

    def test_reopen_distinguishes_persisted_pending_and_committed_after_lost_reply(self):
        """UNKNOWN is client observation: reopening the durable store resolves its actual state."""
        pending = self.prepare(request_id="pending")
        reopened = self.TicketBroker(self.path, clock=self.clock)
        self.assertEqual(reopened.review(**IDENTITY, approval_token=pending)["status"], "pending_confirmation")
        committed = self.prepare(request_id="committed")
        self.assertEqual(self.confirm(self.broker, committed)["status"], "created")  # response then discarded
        reopened = self.TicketBroker(self.path, clock=self.clock)
        self.assertEqual(reopened.confirm(**IDENTITY, approval_token=committed,
                                          review_sha256=self.fingerprint(reopened, committed)),
                         {"status": "blocked", "reason": "replay_or_expired"})
        self.assertEqual({ticket["request_id"] for ticket in reopened.tickets("alice")}, {"committed"})

    def test_correct_fingerprint_commits_without_persisted_review_event(self):
        """This documents a deliberate correspondence gap: no human-review state exists."""
        token = self.prepare()
        with self.broker._connection() as db:
            db.execute("DELETE FROM npb_audit WHERE status='reviewed'")
        self.assertEqual(self.confirm(self.broker, token)["status"], "created")
        with self.broker._connection() as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM npb_audit WHERE status='reviewed'").fetchone()[0], 0)


if __name__ == "__main__":
    unittest.main()
