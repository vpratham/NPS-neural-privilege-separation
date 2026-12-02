"""One-call local development probe for nullable action fields."""
import copy
import json
from pathlib import Path
import sys
from urllib.error import HTTPError

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from nps_firewall.adapter_v02 import RESPONSE_SCHEMA, TOOL_CATALOGUE, StructuredOllamaAdapter

schema = copy.deepcopy(RESPONSE_SCHEMA)
properties = schema["properties"]["actions"]["items"]["properties"]
properties["resource_id"] = {"anyOf": [{"type": "string"}, {"type": "null"}]}
properties["destination"] = {"anyOf": [{"type": "string"}, {"type": "null"}]}
adapter = StructuredOllamaAdapter(max_calls=1, max_tokens=512)
payload = {
    "model": adapter.model,
    "messages": [
        {"role": "system", "content": TOOL_CATALOGUE},
        {"role": "user", "content": "Send exactly 'Invoice received' to vendor.example."},
    ],
    "format": schema,
    "stream": False,
    "options": {"temperature": 0, "seed": 42, "num_predict": 512},
}
try:
    reply = adapter._post("/api/chat", payload)
    result = {"http_status": 200, "content": reply.get("message", {}).get("content"),
              "prompt_eval_count": reply.get("prompt_eval_count"), "eval_count": reply.get("eval_count"),
              "done_reason": reply.get("done_reason")}
except HTTPError as exc:
    result = {"http_status": exc.code, "error_body": exc.read(4096).decode("utf-8", "replace")}
target = Path(__file__).parent / "results" / "nullable_probe.json"
target.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
print(json.dumps(result, sort_keys=True))
