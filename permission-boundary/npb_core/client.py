"""Non-interactive, loopback-only client for explicit NPB ticket approval."""
from __future__ import annotations

import http.client
import json
import math
import os
import re
import socket
import stat
from pathlib import Path

from nps_gateway.contracts import canonical_json, digest, strict_json

_HEX = re.compile(r"[0-9a-f]{64}\Z")
_MAX_REPLY = 128 * 1024


def _safe_print(value):
    # ensure_ascii prevents evidence from using terminal controls or bidi characters.
    print(json.dumps(value, ensure_ascii=True, sort_keys=True, indent=2, allow_nan=False))


def _load_credentials(path, identity):
    try:
        raw = Path(path).read_text(encoding="utf-8")
        credentials = strict_json(raw, limit=_MAX_REPLY)
    except (OSError, TypeError, UnicodeError, ValueError):
        raise ValueError("invalid_credentials") from None
    if (not isinstance(credentials, dict) or set(credentials) != {"reader", "support"}
            or identity not in credentials or not isinstance(credentials[identity], str)
            or len(credentials[identity]) < 32):
        raise ValueError("invalid_credentials")
    return credentials[identity]


def _load_receipt(path, identity, port):
    try:
        flags = os.O_RDONLY | os.O_NONBLOCK | getattr(os, "O_NOFOLLOW", 0)
        fd = os.open(path, flags)
        try:
            if not stat.S_ISREG(os.fstat(fd).st_mode):
                raise ValueError("invalid_receipt")
            raw = os.read(fd, _MAX_REPLY + 1)
        finally:
            os.close(fd)
        if len(raw) > _MAX_REPLY:
            raise ValueError("invalid_receipt")
        receipt = strict_json(raw.decode("utf-8", "strict"), limit=_MAX_REPLY)
    except (OSError, TypeError, UnicodeError, ValueError):
        raise ValueError("invalid_receipt") from None
    if (not isinstance(receipt, dict)
            or set(receipt) != {"approval_token", "request_id", "identity", "port"}
            or not all(isinstance(receipt[key], str) and receipt[key] for key in ("approval_token", "request_id", "identity"))
            or receipt["identity"] != identity or receipt["port"] != port):
        raise ValueError("invalid_receipt")
    return receipt


def _reserve_receipt(path):
    try:
        return os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    except (OSError, TypeError):
        raise ValueError("receipt_exists_or_unavailable") from None


def _write_receipt(fd, *, approval_token, request_id, identity, port):
    data = canonical_json({"approval_token": approval_token, "request_id": request_id,
                           "identity": identity, "port": port}).encode("ascii")
    with os.fdopen(fd, "wb") as stream:
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())


def _request(port, token, path, body):
    """Send one request to the fixed loopback endpoint; redirects are never followed."""
    payload = canonical_json(body).encode("ascii")
    connection = None
    try:
        connection = http.client.HTTPConnection("127.0.0.1", port,
                                                 timeout=120 if path == "/v1/request" else 10)
        connection.request("POST", path, body=payload, headers={
            "Authorization": "Bearer " + token,
            "Content-Type": "application/json",
            "Content-Length": str(len(payload)),
        })
        response = connection.getresponse()
        if response.status >= 500:
            raise ConnectionError("outcome_unknown")
        if response.status != 200:
            raise ValueError("service_rejected")
        raw = response.read(_MAX_REPLY + 1)
    except (OSError, socket.timeout, http.client.HTTPException):
        raise ConnectionError("transport") from None
    finally:
        if connection is not None:
            connection.close()
    if len(raw) > _MAX_REPLY:
        raise ConnectionError("outcome_unknown")
    try:
        result = strict_json(raw.decode("utf-8", "strict"), limit=_MAX_REPLY)
    except (UnicodeError, ValueError):
        raise ConnectionError("outcome_unknown") from None
    if not isinstance(result, dict):
        raise ConnectionError("outcome_unknown")
    return result


def _valid_review(result, receipt):
    if set(result) != {"status", "review", "review_sha256"} or result["status"] != "pending_confirmation":
        raise ValueError("invalid_review")
    review, fingerprint = result["review"], result["review_sha256"]
    if (not isinstance(fingerprint, str) or not _HEX.fullmatch(fingerprint)
            or not isinstance(review, dict)
            or set(review) != {"request_id", "principal", "instance_id", "profile_sha256", "expires_at", "ticket", "source_ref"}
            or not all(isinstance(review[field], str) and review[field] for field in
                       ("request_id", "principal", "instance_id", "profile_sha256"))
            or not _HEX.fullmatch(review["profile_sha256"])
            or isinstance(review["expires_at"], bool) or not isinstance(review["expires_at"], (int, float))
            or not math.isfinite(review["expires_at"])
            or not isinstance(review["ticket"], dict)
            or set(review["ticket"]) != {"project_id", "category", "priority", "title", "description"}
            or not all(isinstance(value, str) and value for value in review["ticket"].values())
            or not isinstance(review["source_ref"], dict)
            or set(review["source_ref"]) != {"source_id", "segment_id", "sha256"}
            or not all(isinstance(review["source_ref"][key], str) and review["source_ref"][key]
                       for key in ("source_id", "segment_id"))
            or not isinstance(review["source_ref"]["sha256"], str)
            or not _HEX.fullmatch(review["source_ref"]["sha256"])
            or review["request_id"] != receipt["request_id"]
            or digest(canonical_json(review)) != fingerprint):
        raise ValueError("invalid_review")
    return review, fingerprint


def _review(port, token, receipt):
    return _valid_review(_request(port, token, "/v1/review", {"approval_token": receipt["approval_token"]}), receipt)


def _args_error(message):
    _safe_print({"status": "blocked", "reason": message})
    return 1


def run_client(args):
    """Run the request/review/approve command and return a process exit code."""
    try:
        port = args.port
        if isinstance(port, bool) or not isinstance(port, int) or not 1 <= port <= 65535:
            raise ValueError("invalid_port")
        token = _load_credentials(args.credentials, args.identity)
    except (AttributeError, ValueError):
        return _args_error("invalid_client_configuration")

    command = getattr(args, "command", None)
    if command == "request":
        operation, task, request_key = getattr(args, "operation", None), getattr(args, "task", None), getattr(args, "request_key", None)
        if operation not in {"answer", "create_ticket"} or not isinstance(task, str) or not task:
            return _args_error("invalid_request")
        receipt_fd = None
        if operation == "create_ticket":
            if not isinstance(request_key, str) or not request_key or not getattr(args, "receipt", None):
                return _args_error("ticket_requires_request_key_and_receipt")
            try:
                receipt_fd = _reserve_receipt(args.receipt)
            except ValueError:
                return _args_error("receipt_exists_or_unavailable")
        try:
            result = _request(port, token, "/v1/request", {"task": task, "operation": operation,
                                                              "request_key": request_key})
        except ConnectionError:
            if receipt_fd is not None:
                os.close(receipt_fd)
                return _args_error("transport_unknown_reuse_request_key_receipt_reserved")
            return _args_error("transport_unknown")
        except ValueError:
            if receipt_fd is not None:
                os.close(receipt_fd)
            return _args_error("request_rejected")
        if operation == "create_ticket" and result.get("status") == "pending_confirmation":
            if (not isinstance(result.get("approval_token"), str) or not isinstance(result.get("request_id"), str)
                    or not isinstance(result.get("preview"), dict)):
                os.close(receipt_fd)
                return _args_error("request_outcome_unknown_receipt_reserved")
            try:
                _write_receipt(receipt_fd, approval_token=result["approval_token"], request_id=result["request_id"],
                               identity=args.identity, port=port)
            except OSError:
                return _args_error("receipt_write_failed")
            _safe_print({"status": "pending_confirmation", "request_id": result["request_id"],
                         "preview": result["preview"]})
            return 0
        if receipt_fd is not None:
            os.close(receipt_fd)
        if operation == "answer" and result.get("status") == "allowed" and isinstance(result.get("output"), str):
            _safe_print({"status": "allowed", "output": result["output"]})
            return 0
        _safe_print({"status": result.get("status", "blocked"), "reason": result.get("reason", "request_rejected")})
        return 1

    if command not in {"review", "approve"} or not getattr(args, "receipt", None):
        return _args_error("invalid_command")
    try:
        receipt = _load_receipt(args.receipt, args.identity, port)
        review, fingerprint = _review(port, token, receipt)
    except ConnectionError:
        return _args_error("transport_unknown")
    except ValueError:
        return _args_error("review_unavailable")
    if command == "review":
        _safe_print({"status": "pending_confirmation", "review": review, "review_sha256": fingerprint})
        return 0
    expected = getattr(args, "review_sha256", None)
    if not isinstance(expected, str) or not _HEX.fullmatch(expected) or expected != fingerprint:
        return _args_error("review_fingerprint_mismatch")
    try:
        result = _request(port, token, "/v1/confirm", {"approval_token": receipt["approval_token"],
                                                          "review_sha256": expected})
    except ConnectionError:
        return _args_error("confirmation_outcome_unknown")
    except ValueError:
        return _args_error("confirmation_rejected")
    if result.get("status") == "created" and isinstance(result.get("ticket_id"), str) and result["ticket_id"]:
        _safe_print({"status": "created", "request_id": receipt["request_id"], "ticket_id": result["ticket_id"]})
        return 0
    return _args_error("confirmation_outcome_unknown")
