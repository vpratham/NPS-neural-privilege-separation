"""Host-owned, one-use approval broker for the NPB ticket demonstration.

The model never receives an approval token.  A token only authorizes the
already canonicalized ticket stored by :meth:`prepare`; confirmation accepts no
model-controlled ticket fields.
"""

from __future__ import annotations

import hmac
import json
import secrets
import sqlite3
import time
from pathlib import Path
from typing import Callable

from nps_gateway.contracts import canonical_json, digest, identifier
from nps_gateway.store import Gateway


_TICKET_KEYS = frozenset({"project_id", "category", "priority", "title", "description"})
_TEXT_LIMITS = {"project_id": 80, "category": 80, "priority": 80, "title": 500, "description": 8_000}
_DECISION_STATUS = frozenset({"blocked", "error", "allowed", "refused"})
_DECISION_REASON = frozenset({
    "action_not_allowed", "capability_denied", "invalid_request",
    "invalid_request_key", "duplicate_request",
    "provider_or_source_error", "invalid_proposal", "model_refused",
    "source_not_allowed", "operation_mismatch", "host_rendered_quote",
    "action_values_not_allowed",
})


class TicketBroker(Gateway):
    """SQLite-local ticket effect with approval and capability binding.

    This subclass deliberately reuses Gateway's safe database creation,
    connection configuration, and transaction helper.  Its tables are prefixed
    ``npb_`` so existing note grants keep their original behavior.
    """

    def __init__(self, database: str | Path, *, clock: Callable[[], float] = time.time):
        super().__init__(database, clock=clock)
        with self._connection() as db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS npb_ticket_grants (
                    token_hash TEXT PRIMARY KEY,
                    principal TEXT NOT NULL,
                    instance_id TEXT NOT NULL,
                    profile_hash TEXT NOT NULL,
                    request_id TEXT NOT NULL UNIQUE,
                    ticket_json TEXT NOT NULL,
                    ticket_sha256 TEXT NOT NULL,
                    expires REAL NOT NULL,
                    state TEXT NOT NULL CHECK(state IN ('PENDING', 'COMMITTED', 'EXPIRED')),
                    ticket_id TEXT,
                    created_at REAL NOT NULL
                );
                CREATE TABLE IF NOT EXISTS npb_tickets (
                    ticket_id TEXT PRIMARY KEY,
                    principal TEXT NOT NULL,
                    instance_id TEXT NOT NULL,
                    profile_hash TEXT NOT NULL,
                    request_id TEXT NOT NULL UNIQUE,
                    ticket_json TEXT NOT NULL,
                    ticket_sha256 TEXT NOT NULL,
                    created_at REAL NOT NULL
                );
                CREATE TABLE IF NOT EXISTS npb_ticket_sources (
                    request_id TEXT PRIMARY KEY,
                    source_id TEXT NOT NULL,
                    segment_id TEXT NOT NULL,
                    source_sha256 TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS npb_audit (
                    sequence INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp REAL NOT NULL,
                    principal TEXT NOT NULL,
                    instance_id TEXT,
                    profile_hash TEXT,
                    request_sha256 TEXT,
                    status TEXT NOT NULL,
                    reason TEXT NOT NULL,
                    ticket_id TEXT,
                    ticket_sha256 TEXT
                );
            """)

    @staticmethod
    def _profile_hash(value: str) -> str:
        if not isinstance(value, str) or len(value) != 64:
            raise ValueError("invalid_profile_hash")
        try:
            int(value, 16)
        except ValueError as exc:
            raise ValueError("invalid_profile_hash") from exc
        return value.lower()

    @staticmethod
    def _ticket(ticket: dict) -> tuple[str, str]:
        if type(ticket) is not dict or set(ticket) != _TICKET_KEYS:
            raise ValueError("ticket_schema")
        for field, limit in _TEXT_LIMITS.items():
            value = ticket[field]
            if type(value) is not str or not value or len(value) > limit:
                raise ValueError("invalid_ticket")
            try:
                value.encode("utf-8", "strict")
            except UnicodeError as exc:
                raise ValueError("invalid_ticket") from exc
        # Canonical serialization is the immutable argument set bound to approval.
        ticket_json = canonical_json(ticket)
        if len(ticket_json.encode("utf-8")) > 16_384:
            raise ValueError("ticket_too_large")
        return ticket_json, digest(ticket_json)

    @staticmethod
    def _source_ref(source_ref: dict | None) -> tuple[str, str, str] | None:
        if source_ref is None:
            return None
        if type(source_ref) is not dict or set(source_ref) != {"source_id", "segment_id", "sha256"}:
            raise ValueError("source_ref_schema")
        source_id = identifier(source_ref["source_id"])
        segment_id = identifier(source_ref["segment_id"])
        sha256 = source_ref["sha256"]
        if not isinstance(sha256, str) or len(sha256) != 64:
            raise ValueError("invalid_source_ref")
        try:
            int(sha256, 16)
        except ValueError as exc:
            raise ValueError("invalid_source_ref") from exc
        return source_id, segment_id, sha256.lower()

    @staticmethod
    def _token_hash(token: str) -> str | None:
        if not isinstance(token, str) or len(token) > 256 or not token.isascii():
            return None
        return digest(token)

    @staticmethod
    def _identity(principal: str, instance_id: str, profile_hash: str) -> tuple[str, str, str]:
        return identifier(principal), identifier(instance_id), TicketBroker._profile_hash(profile_hash)

    def _audit(self, db: sqlite3.Connection, *, principal: str, instance_id: str | None,
               profile_hash: str | None, request_id: str | None, status: str, reason: str,
               ticket_id: str | None = None, ticket_sha256: str | None = None) -> None:
        db.execute("""INSERT INTO npb_audit(
                       timestamp,principal,instance_id,profile_hash,request_sha256,status,reason,ticket_id,ticket_sha256
                       ) VALUES(?,?,?,?,?,?,?,?,?)""",
                   (self.clock(), principal, instance_id, profile_hash,
                    digest(request_id) if request_id else None, status, reason, ticket_id, ticket_sha256))

    def prepare(self, *, principal: str, instance_id: str, profile_hash: str, request_id: str,
                ticket: dict, ttl_seconds: int = 300, source_ref: dict | None = None) -> str:
        """Persist host-validated ticket arguments and return an opaque approval token."""
        principal, instance_id, profile_hash = self._identity(principal, instance_id, profile_hash)
        request_id = identifier(request_id)
        if type(ttl_seconds) is not int or not 1 <= ttl_seconds <= 3600:
            raise ValueError("invalid_ttl")
        ticket_json, ticket_sha256 = self._ticket(ticket)
        source = self._source_ref(source_ref)
        token = secrets.token_urlsafe(32)
        with self._transaction() as db:
            try:
                db.execute("""INSERT INTO npb_ticket_grants(
                               token_hash,principal,instance_id,profile_hash,request_id,ticket_json,ticket_sha256,
                               expires,state,ticket_id,created_at
                           ) VALUES(?,?,?,?,?,?,?,?, 'PENDING', NULL, ?)""",
                           (digest(token), principal, instance_id, profile_hash, request_id, ticket_json,
                            ticket_sha256, self.clock() + ttl_seconds, self.clock()))
            except sqlite3.IntegrityError as exc:
                raise ValueError("request_already_prepared") from exc
            if source is not None:
                db.execute("INSERT INTO npb_ticket_sources VALUES (?, ?, ?, ?)", (request_id, *source))
            self._audit(db, principal=principal, instance_id=instance_id, profile_hash=profile_hash,
                        request_id=request_id, status="prepared", reason="host_validated",
                        ticket_sha256=ticket_sha256)
        return token

    def _pending_grant(self, db, principal, instance_id, profile_hash, approval_token):
        token_hash = self._token_hash(approval_token)
        grant = db.execute("SELECT * FROM npb_ticket_grants WHERE token_hash=?", (token_hash or "",)).fetchone()
        reason = None
        if grant is None:
            reason = "unknown_approval"
        elif grant["principal"] != principal:
            reason = "principal_mismatch"
        elif grant["instance_id"] != instance_id:
            reason = "instance_mismatch"
        elif not hmac.compare_digest(grant["profile_hash"], profile_hash):
            reason = "profile_mismatch"
        elif grant["state"] != "PENDING":
            reason = "replay_or_expired"
        elif grant["expires"] <= self.clock():
            db.execute("UPDATE npb_ticket_grants SET state='EXPIRED' WHERE token_hash=?", (token_hash,))
            reason = "expired"
        if reason:
            self._audit(db, principal=principal, instance_id=instance_id, profile_hash=profile_hash,
                        request_id=grant["request_id"] if grant and grant["principal"] == principal else None,
                        status="blocked", reason=reason)
            return None, {"status": "blocked", "reason": reason}
        return grant, None

    @staticmethod
    def _review(db, grant):
        source = db.execute("SELECT source_id,segment_id,source_sha256 FROM npb_ticket_sources WHERE request_id=?",
                            (grant["request_id"],)).fetchone()
        return {"request_id": grant["request_id"], "principal": grant["principal"],
                "instance_id": grant["instance_id"], "profile_sha256": grant["profile_hash"],
                "expires_at": grant["expires"], "ticket": json.loads(grant["ticket_json"]),
                "source_ref": {"source_id": source["source_id"], "segment_id": source["segment_id"],
                               "sha256": source["source_sha256"]} if source else None}

    def review(self, *, principal: str, instance_id: str, profile_hash: str, approval_token: str) -> dict:
        """Return the stored intent for review without creating a ticket or extending expiry."""
        principal, instance_id, profile_hash = self._identity(principal, instance_id, profile_hash)
        with self._transaction() as db:
            grant, error = self._pending_grant(db, principal, instance_id, profile_hash, approval_token)
            if error:
                return error
            review = self._review(db, grant)
            self._audit(db, principal=principal, instance_id=instance_id, profile_hash=profile_hash,
                        request_id=grant["request_id"], status="reviewed", reason="stored_preview",
                        ticket_sha256=grant["ticket_sha256"])
            return {"status": "pending_confirmation", "review": review,
                    "review_sha256": digest(canonical_json(review))}

    def confirm(self, *, principal: str, instance_id: str, profile_hash: str,
                approval_token: str, review_sha256: str) -> dict:
        """Match the reviewed intent, spend its approval and atomically create the stored ticket."""
        principal, instance_id, profile_hash = self._identity(principal, instance_id, profile_hash)
        with self._transaction() as db:
            grant, error = self._pending_grant(db, principal, instance_id, profile_hash, approval_token)
            if error:
                return error
            expected = digest(canonical_json(self._review(db, grant)))
            if (not isinstance(review_sha256, str) or not review_sha256.isascii()
                    or not hmac.compare_digest(review_sha256, expected)):
                self._audit(db, principal=principal, instance_id=instance_id, profile_hash=profile_hash,
                            request_id=grant["request_id"], status="blocked", reason="review_mismatch")
                return {"status": "blocked", "reason": "review_mismatch"}

            ticket_id = secrets.token_hex(16)
            # The stored canonical JSON, never caller input, is the ticket effect.
            db.execute("""INSERT INTO npb_tickets(
                           ticket_id,principal,instance_id,profile_hash,request_id,ticket_json,ticket_sha256,created_at
                       ) VALUES(?,?,?,?,?,?,?,?)""",
                       (ticket_id, grant["principal"], grant["instance_id"], grant["profile_hash"],
                        grant["request_id"], grant["ticket_json"], grant["ticket_sha256"], self.clock()))
            db.execute("UPDATE npb_ticket_grants SET state='COMMITTED', ticket_id=? WHERE token_hash=?",
                       (ticket_id, grant["token_hash"]))
            self._audit(db, principal=principal, instance_id=instance_id, profile_hash=profile_hash,
                        request_id=grant["request_id"], status="created", reason="approved_ticket",
                        ticket_id=ticket_id, ticket_sha256=grant["ticket_sha256"])
            return {"status": "created", "ticket_id": ticket_id}

    def record_decision(self, *, principal: str, instance_id: str, profile_hash: str,
                        request_id: str, status: str, reason: str) -> None:
        """Record safe service metadata; raw model output and ticket text never enter audit."""
        principal, instance_id, profile_hash = self._identity(principal, instance_id, profile_hash)
        request_id = identifier(request_id)
        if status not in _DECISION_STATUS or reason not in _DECISION_REASON:
            raise ValueError("invalid_decision")
        with self._transaction() as db:
            self._audit(db, principal=principal, instance_id=instance_id, profile_hash=profile_hash,
                        request_id=request_id, status=status, reason=reason)

    def audit(self, principal: str, *, limit: int = 100) -> list[dict]:
        principal = identifier(principal)
        if type(limit) is not int or not 1 <= limit <= 1000:
            raise ValueError("invalid_limit")
        with self._connection() as db:
            return [dict(row) for row in db.execute("""SELECT sequence,timestamp,instance_id,profile_hash,
                                                       request_sha256,status,reason,ticket_id,ticket_sha256
                                                       FROM npb_audit WHERE principal=?
                                                       ORDER BY sequence DESC LIMIT ?""", (principal, limit))]

    def tickets(self, principal: str) -> list[dict]:
        principal = identifier(principal)
        with self._connection() as db:
            rows = db.execute("""SELECT t.ticket_id,t.instance_id,t.profile_hash,t.request_id,t.ticket_json,t.created_at,
                                      s.source_id,s.segment_id,s.source_sha256
                               FROM npb_tickets AS t LEFT JOIN npb_ticket_sources AS s USING(request_id)
                               WHERE t.principal=? ORDER BY t.created_at,t.ticket_id""", (principal,))
            return [{"ticket_id": row["ticket_id"], "instance_id": row["instance_id"],
                     "profile_hash": row["profile_hash"], "request_id": row["request_id"],
                     "ticket": json.loads(row["ticket_json"]), "created_at": row["created_at"],
                     **({"source_ref": {"source_id": row["source_id"], "segment_id": row["segment_id"],
                                          "sha256": row["source_sha256"]}}
                        if row["source_id"] is not None else {})}
                    for row in rows]
