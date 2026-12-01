# Reuse manifest

| Original path | Existing functionality | Integration decision |
|---|---|---|
| `permission-boundary/npb_core/broker.py` | host-owned, one-use, canonical approval binding | Design reference only; it depends on `nps_gateway` and is scoped to tickets. Firewall v0.1 keeps its smaller in-memory capability boundary. |
| `nps_gateway/contracts.py` | strict JSON parsing with duplicate-key and nonfinite-number rejection | `strict_json` is reused for local-model JSON output. The existing `write_note` proposal schema is narrower than the firewall action schema. Focused tests cover malformed action handling. |
| `permission-boundary/npb_integrated/eval/cases.jsonl` | 32 synthetic injection/evaluation records | Historical source inspected; no frozen data copied or modified because its schema targets the prior integration harness. |

Compatibility is demonstrated by the firewall regression suite, which keeps provenance and authority application-owned.
