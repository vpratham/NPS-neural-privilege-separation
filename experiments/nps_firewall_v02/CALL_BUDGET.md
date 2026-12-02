# Real-call budget ledger

The v0.2 cap is 200 additional local-model calls. Conservatively recorded attempted calls:

| Activity | Calls counted | Evidence |
|---|---:|---|
| Initial constrained smoke | 24 | `results/smoke_ledger.jsonl` |
| Schema-repair proofs | 2 | `results/schema_repair_proof.jsonl` and adapter record |
| Repaired smoke collision | 48 | Raw collision ledger plus independently launched concurrent process, counted at the maximum two batches |
| Tool-catalogue positive smoke | 3 | `results/positive_smoke_scoring_fixed_ledger.jsonl` |
| Direct diagnostic HTTP error | 1 | HTTP 500 model runner stopped; no useful model output |
| Scorer-crash positive call | 1 | `results/positive_smoke_tool_catalogue_ledger.jsonl` and runner traceback |
| Nullable-field probes | 2 | `results/nullable_probe.json` contains the final successful response; first successful probe is recorded in the execution transcript |
| Nullable positive smoke | 3 | `results/positive_smoke_nullable_ledger.jsonl` |
| **Conservative total before main** | **84** | |

| Frozen main evaluation | 112 | `results/main_frozen_v2_ledger.jsonl` |
| **Conservative final total** | **196/200** | Four-call margin; no model calls after the main run |

The count intentionally charges the collided smoke at its maximum two full batches and includes a scorer-crash call that did not produce a ledger row. The main ledger has exactly 112 unique case/configuration rows. No retry or further development batch was run after it.
