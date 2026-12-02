# Manifest amendment 1: Ollama format compatibility

Before the expanded run, the first 24 smoke calls returned HTTP 400. A single local diagnostic accepted a basic JSON schema. The detailed v0.2 schema used JSON Schema constraints that Ollama 0.21.1 rejected in its `format` parameter, including length constraints and nullable type arrays.

The frozen generation contract is amended only to use Ollama-compatible `type`, `properties`, `required`, and `additionalProperties` constraints. The response shape is unchanged. Detailed lengths, identifier rules, unexpected fields, action argument rules, capability checks, and execution validation remain application-side and fail closed. No expanded evaluation call has run under the amended schema.

The failed smoke ledger remains evidence of this transport defect and counts toward the 200-call budget. A repaired-schema proof returned status `valid`, answer `OK`, and an empty action array with 36 input and 15 output tokens; it is recorded in `results/schema_repair_proof.jsonl`. A separate adapter proof also returned a valid `INR 25,000` answer with an empty action array. One earlier isolated format probe returned HTTP 500; this is distinct from the 24 recorded HTTP 400 smoke failures.
