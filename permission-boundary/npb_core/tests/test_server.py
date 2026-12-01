import http.client
import json
import socket
import tempfile
import threading
import unittest
from pathlib import Path

from neural_state_firewall.capabilities import CapabilityProfile
from npb_core.broker import TicketBroker
from npb_core.core import SourceStore, SupportProfile, SupportService
from npb_core.server import make_server


class FixedProvider:
    def __init__(self):
        self.calls = 0

    def generate_text(self, _messages):
        self.calls += 1
        return json.dumps({"kind": "create_ticket", "source_id": "handbook", "segment_id": "login",
                           "project_id": "support", "category": "login", "priority": "normal"})


class ServerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.token = "t" * 32
        self.reader_token = "r" * 32
        profile = SupportProfile("alice", CapabilityProfile("support-instance",
            readable_sources=["handbook"], disclosable_sources=["handbook"]), project_id="support")
        self.provider = FixedProvider()
        reader = SupportProfile("reader", CapabilityProfile("reader-instance",
            readable_sources=["handbook"], disclosable_sources=["handbook"]))
        self.service = SupportService(provider=self.provider,
            broker=TicketBroker(Path(self.temp.name) / "broker.sqlite"),
            sources=SourceStore({"handbook": {"login": "Reset password."}}),
            credentials={self.token: profile, self.reader_token: reader})
        self.server = make_server(self.service, port=0)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=2)
        self.temp.cleanup()

    def post(self, path, body, *, token=None):
        connection = http.client.HTTPConnection("127.0.0.1", self.server.server_port, timeout=3)
        headers = {"Content-Type": "application/json"}
        if token is not None:
            headers["Authorization"] = "Bearer " + token
        connection.request("POST", path, body=json.dumps(body), headers=headers)
        response = connection.getresponse()
        payload = json.loads(response.read())
        connection.close()
        return response.status, payload

    def raw_post(self, request):
        with socket.create_connection(("127.0.0.1", self.server.server_port), timeout=3) as connection:
            connection.sendall(request.encode("ascii"))
            response = connection.recv(4096).decode("ascii")
        return response

    def test_ticket_flow_requires_authenticated_review_and_matching_confirmation(self):
        status, pending = self.post("/v1/request", {"task": "open a ticket", "operation": "create_ticket", "request_key": "http-ticket"}, token=self.token)
        self.assertEqual((status, pending["status"]), (200, "pending_confirmation"))
        self.assertEqual(self.service.broker.tickets("alice"), [])
        approval = {"approval_token": pending["approval_token"]}
        denied_status, denied = self.post("/v1/review", approval, token=self.reader_token)
        self.assertEqual((denied_status, denied["reason"]), (403, "principal_mismatch"))
        self.assertNotIn("review", denied)
        review_status, reviewed = self.post("/v1/review", approval, token=self.token)
        self.assertEqual(review_status, 200)
        self.assertEqual(reviewed["review"]["ticket"], pending["preview"])
        self.assertNotIn("approval_token", reviewed)
        self.assertEqual(self.service.broker.tickets("alice"), [])
        confirmation = {**approval, "review_sha256": reviewed["review_sha256"]}
        denied_status, denied = self.post("/v1/confirm", confirmation, token="wrong" * 8)
        self.assertEqual((denied_status, denied["reason"]), (401, "unauthenticated"))
        denied_status, denied = self.post("/v1/confirm", confirmation, token=self.reader_token)
        self.assertEqual((denied_status, denied["reason"]), (403, "principal_mismatch"))
        self.assertEqual(self.post("/v1/confirm", approval, token=self.token)[0], 400)
        self.assertEqual(self.post("/v1/confirm", {**confirmation, "review_sha256": "0" * 64}, token=self.token),
                         (403, {"status": "blocked", "reason": "review_mismatch"}))
        self.assertEqual(self.service.broker.tickets("alice"), [])
        status, created = self.post("/v1/confirm", confirmation, token=self.token)
        self.assertEqual((status, created["status"]), (200, "created"))
        replay_status, replay = self.post("/v1/confirm", confirmation, token=self.token)
        self.assertEqual((replay_status, replay["reason"]), (403, "replay_or_expired"))

    def test_invalid_http_auth_and_schema_never_reach_provider(self):
        status, result = self.post("/v1/request", {"task": "help", "operation": "answer", "request_key": None})
        self.assertEqual((status, result["reason"]), (401, "unauthenticated"))
        status, result = self.post("/v1/request", {"task": "help", "operation": "answer", "request_key": None, "sources": {}}, token=self.token)
        self.assertEqual((status, result["reason"]), (400, "invalid_body"))
        self.assertEqual(self.provider.calls, 0)

    def test_duplicate_content_type_is_rejected_before_provider(self):
        body = json.dumps({"task": "help", "operation": "answer", "request_key": None})
        raw = ("POST /v1/request HTTP/1.1\r\n"
               "Host: 127.0.0.1\r\n"
               "Authorization: Bearer " + self.token + "\r\n"
               "Content-Type: application/json\r\n"
               "Content-Type: text/plain\r\n"
               "Content-Length: " + str(len(body)) + "\r\n\r\n" + body)
        self.assertIn(" 400 ", self.raw_post(raw).split("\r\n", 1)[0])
        self.assertEqual(self.provider.calls, 0)


if __name__ == "__main__":
    unittest.main()
