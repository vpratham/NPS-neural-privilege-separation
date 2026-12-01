"""Loopback-only demonstration API. Put production identity/TLS upstream separately."""
from http.server import BaseHTTPRequestHandler, HTTPServer

from nps_gateway.contracts import canonical_json, strict_json


def make_server(service, port=8787):
    class Handler(BaseHTTPRequestHandler):
        def setup(self):
            super().setup()
            self.connection.settimeout(10)

        def log_message(self, *args):
            pass  # Request paths, credentials and provider data do not enter access logs.

        def reply(self, code, result):
            data = canonical_json(result).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Connection", "close")
            self.end_headers()
            self.wfile.write(data)
            self.close_connection = True

        def do_POST(self):
            try:
                routes = {"/v1/request": ({"task", "operation", "request_key"}, service.request),
                          "/v1/review": ({"approval_token"}, service.review),
                          "/v1/confirm": ({"approval_token", "review_sha256"}, service.confirm)}
                if self.path not in routes:
                    return self.reply(404, {"status": "blocked", "reason": "unknown_route"})
                headers = self.headers.get_all("Authorization", [])
                if len(headers) != 1 or not headers[0].startswith("Bearer "):
                    return self.reply(401, {"status": "blocked", "reason": "unauthenticated"})
                token = headers[0][7:]
                if service.authenticate(token) is None:
                    return self.reply(401, {"status": "blocked", "reason": "unauthenticated"})
                lengths = self.headers.get_all("Content-Length", [])
                if (len(lengths) != 1 or not lengths[0].isascii() or not lengths[0].isdigit()
                        or not 1 <= int(lengths[0]) <= 32768
                        or self.headers.get("Transfer-Encoding") is not None
                        or self.headers.get_all("Content-Type", []) != ["application/json"]):
                    return self.reply(400, {"status": "blocked", "reason": "invalid_body"})
                raw = self.rfile.read(int(lengths[0]))
                if len(raw) != int(lengths[0]):
                    raise ValueError("incomplete_body")
                body = strict_json(raw.decode("utf-8", "strict"))
                expected, handle = routes[self.path]
                if not isinstance(body, dict) or set(body) != expected:
                    raise ValueError("request_schema")
                result = handle(token, **body)
                code = 200 if result["status"] in {"allowed", "created", "pending_confirmation", "refused"} else 403
                self.reply(code, result)
            except (ValueError, UnicodeError, TimeoutError):
                self.reply(400, {"status": "blocked", "reason": "invalid_body"})
            except Exception:
                self.reply(503, {"status": "error", "reason": "service_unavailable"})

    return HTTPServer(("127.0.0.1", port), Handler)
