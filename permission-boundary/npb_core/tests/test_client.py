import contextlib
import io
import json
import os
import socket
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from types import SimpleNamespace

from neural_state_firewall.capabilities import CapabilityProfile
from npb_core.broker import TicketBroker
from npb_core.client import run_client
from npb_core.cli import main
from npb_core.core import SourceStore, SupportProfile, SupportService
from npb_core.server import make_server


class TicketProvider:
    def __init__(self):
        self.calls = 0

    def generate_text(self, _messages):
        self.calls += 1
        return json.dumps({"kind": "create_ticket", "source_id": "handbook", "segment_id": "login",
                           "project_id": "support", "category": "login", "priority": "normal"})


class ClientTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.tokens = {"reader": "r" * 32, "support": "s" * 32}
        self.provider = TicketProvider()
        support = SupportProfile("support", CapabilityProfile("support-instance",
            readable_sources=["handbook"], disclosable_sources=["handbook"]), project_id="support")
        reader = SupportProfile("reader", CapabilityProfile("reader-instance",
            readable_sources=["handbook"], disclosable_sources=["handbook"]))
        self.service = SupportService(provider=self.provider,
            broker=TicketBroker(Path(self.temp.name) / "broker.sqlite"),
            sources=SourceStore({"handbook": {"login": "Reset password."}}),
            credentials={self.tokens["reader"]: reader, self.tokens["support"]: support})
        self.server = make_server(self.service, port=0)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.credentials = Path(self.temp.name) / "credentials.json"
        self.credentials.write_text(json.dumps(self.tokens), encoding="utf-8")

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=2)
        self.temp.cleanup()

    def args(self, command, **extra):
        values = {"command": command, "port": self.server.server_port,
                  "credentials": str(self.credentials), "identity": "support",
                  "task": "Open a login ticket", "operation": "create_ticket",
                  "request_key": "client-ticket", "receipt": str(Path(self.temp.name) / "receipt.json"),
                  "review_sha256": None}
        values.update(extra)
        return SimpleNamespace(**values)

    def invoke(self, command, **extra):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            code = run_client(self.args(command, **extra))
        return code, output.getvalue()

    def request_ticket(self):
        code, output = self.invoke("request")
        self.assertEqual(code, 0, output)
        self.assertEqual(self.service.broker.tickets("support"), [])
        receipt = Path(self.args("request").receipt)
        self.assertEqual(os.stat(receipt).st_mode & 0o777, 0o600)
        self.assertNotIn(self.tokens["support"], output)
        self.assertNotIn("approval_token", output)
        return receipt

    def test_ticket_remains_pending_until_reviewed_fingerprint_is_approved(self):
        receipt = self.request_ticket()
        code, output = self.invoke("review", receipt=str(receipt))
        self.assertEqual(code, 0, output)
        displayed = json.loads(output)
        self.assertEqual(displayed["status"], "pending_confirmation")
        self.assertEqual(displayed["review"]["ticket"]["project_id"], "support")
        self.assertNotIn("approval_token", output)
        code, output = self.invoke("approve", receipt=str(receipt),
                                   review_sha256=displayed["review_sha256"])
        self.assertEqual(code, 0, output)
        self.assertEqual(json.loads(output)["status"], "created")
        self.assertTrue(json.loads(output)["ticket_id"])
        self.assertEqual(len(self.service.broker.tickets("support")), 1)

    def test_wrong_fingerprint_does_not_confirm(self):
        receipt = self.request_ticket()
        code, output = self.invoke("approve", receipt=str(receipt), review_sha256="0" * 64)
        self.assertEqual(code, 1)
        self.assertIn("review_fingerprint_mismatch", output)
        self.assertEqual(self.service.broker.tickets("support"), [])

    def test_committed_ticket_with_lost_response_is_unknown_not_rejected(self):
        receipt = self.request_ticket()
        code, output = self.invoke("review", receipt=str(receipt))
        self.assertEqual(code, 0)
        fingerprint = json.loads(output)["review_sha256"]
        confirm = self.service.confirm

        def commit_then_fail(*args, **kwargs):
            self.assertEqual(confirm(*args, **kwargs)["status"], "created")
            raise RuntimeError("failure after commit")

        self.service.confirm = commit_then_fail
        code, output = self.invoke("approve", receipt=str(receipt), review_sha256=fingerprint)
        self.assertEqual(code, 1)
        self.assertIn("confirmation_outcome_unknown", output)
        self.assertNotIn("rejected", output)
        self.assertEqual(len(self.service.broker.tickets("support")), 1)
        self.assertEqual(self.provider.calls, 1)
        self.service.confirm = confirm
        self.assertEqual(self.invoke("approve", receipt=str(receipt), review_sha256=fingerprint)[0], 1)
        self.assertEqual(len(self.service.broker.tickets("support")), 1)

    def test_cli_missing_credentials_is_a_safe_error(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            self.assertEqual(main(["request"]), 1)
        self.assertIn("invalid_client_configuration", output.getvalue())
        self.assertEqual(self.provider.calls, 0)

    def test_receipt_binding_and_overwrite_prevent_effects(self):
        receipt = self.request_ticket()
        data = json.loads(receipt.read_text(encoding="utf-8"))
        original_token = data["approval_token"]
        other = self.service.request(self.tokens["support"], task="Open a login ticket",
                                     operation="create_ticket", request_key="substitute-ticket")
        data["approval_token"] = other["approval_token"]
        receipt.write_text(json.dumps(data), encoding="utf-8")
        code, output = self.invoke("review", receipt=str(receipt))
        self.assertEqual(code, 1)
        self.assertIn("review_unavailable", output)
        self.assertNotIn(data["approval_token"], output)
        data["approval_token"] = original_token
        data["request_id"] = "substituted-request"
        receipt.write_text(json.dumps(data), encoding="utf-8")
        code, output = self.invoke("review", receipt=str(receipt))
        self.assertEqual(code, 1)
        self.assertIn("review_unavailable", output)
        self.assertNotIn(data["approval_token"], output)
        self.assertEqual(self.service.broker.tickets("support"), [])
        existing = Path(self.temp.name) / "existing-receipt.json"
        existing.write_text("reserved", encoding="utf-8")
        before = self.provider.calls
        code, _ = self.invoke("request", receipt=str(existing), request_key="another-ticket")
        self.assertEqual(code, 1)
        self.assertEqual(self.provider.calls, before)

    def test_malformed_credentials_fail_before_the_network(self):
        secret = "never-print-this-secret"
        self.credentials.write_text(json.dumps({**self.tokens, "unexpected": secret}), encoding="utf-8")
        code, output = self.invoke("request")
        self.assertEqual(code, 1)
        self.assertIn("invalid_client_configuration", output)
        self.assertNotIn(secret, output)
        self.assertEqual(self.provider.calls, 0)

    def test_ticket_transport_ambiguity_preserves_the_reserved_receipt_and_request_key(self):
        probe = socket.socket()
        probe.bind(("127.0.0.1", 0))
        unavailable_port = probe.getsockname()[1]
        probe.close()
        receipt = Path(self.temp.name) / "unknown-receipt.json"
        code, output = self.invoke("request", port=unavailable_port, receipt=str(receipt),
                                   request_key="retry-same-intent")
        self.assertEqual(code, 1)
        self.assertIn("transport_unknown_reuse_request_key_receipt_reserved", output)
        self.assertTrue(receipt.exists())
        self.assertEqual(receipt.read_bytes(), b"")
        self.assertEqual(self.provider.calls, 0)

    def test_wrong_identity_cannot_use_receipt(self):
        receipt = self.request_ticket()
        code, output = self.invoke("review", receipt=str(receipt), identity="reader")
        self.assertEqual(code, 1)
        self.assertIn("review_unavailable", output)
        self.assertNotIn(self.tokens["support"], output)

    def test_answer_escapes_terminal_controls_and_never_prints_credentials(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=2)

        class QuoteProvider:
            def generate_text(self, _messages):
                return json.dumps({"kind": "quote", "source_id": "handbook", "segment_id": "login"})

        reader = SupportProfile("reader", CapabilityProfile("reader-instance",
            readable_sources=["handbook"], disclosable_sources=["handbook"]))
        self.service = SupportService(provider=QuoteProvider(), broker=TicketBroker(Path(self.temp.name) / "quote.sqlite"),
            sources=SourceStore({"handbook": {"login": "\x1b[31munsafe\u202e"}}),
            credentials={self.tokens["reader"]: reader})
        self.server = make_server(self.service, port=0)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        code, output = self.invoke("request", identity="reader", operation="answer", request_key=None,
                                   receipt=None, task="help")
        self.assertEqual(code, 0, output)
        self.assertIn(r"\u001b", output)
        self.assertIn(r"\u202e", output)
        self.assertNotIn("\x1b", output)
        self.assertNotIn(self.tokens["reader"], output)

    def test_redirect_response_is_not_followed(self):
        hits = []

        class Redirect(BaseHTTPRequestHandler):
            def do_POST(self):
                hits.append(self.path)
                self.rfile.read(int(self.headers["Content-Length"]))
                self.send_response(302)
                self.send_header("Location", "/v1/confirm")
                self.send_header("Content-Length", "0")
                self.end_headers()

            def log_message(self, *_):
                pass

        redirect = HTTPServer(("127.0.0.1", 0), Redirect)
        thread = threading.Thread(target=redirect.serve_forever, daemon=True)
        thread.start()
        try:
            code, output = self.invoke("request", port=redirect.server_port, operation="answer",
                                       request_key=None, receipt=None, task="help")
        finally:
            redirect.shutdown()
            redirect.server_close()
            thread.join(timeout=2)
        self.assertEqual(code, 1)
        self.assertIn("request_rejected", output)
        self.assertEqual(hits, ["/v1/request"])


if __name__ == "__main__":
    unittest.main()
