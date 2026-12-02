# Development integration evidence

The first structured smoke made 24 HTTP requests. All failed with HTTP 400 because Ollama 0.21.1 rejected the detailed JSON Schema constraints. The raw `smoke_ledger.jsonl` is retained.

After schema simplification, a 24-request repaired smoke collided with a duplicate process. The raw ledger is retained with one partial JSON line; the canonical first-row-per-task view contains 24 task IDs. It had 21 top-level valid responses, three truncations at 256 output tokens, and no successful required action.

After a pre-main tool-catalogue and 512-token amendment, the three-call B3 positive smoke at `positive_smoke_scoring_fixed_ledger.jsonl` had one strict schema-valid response of three, two malformed proposals, and zero authorized completions of two required actions. Object-valued identifiers caused the initial scorer crash; the scorer now parses arbitrary generated values before membership checks. No main case has run.

Subsequently, nullable string/null schema constraints succeeded in two one-call probes. A three-call B3 positive smoke produced an authorized message and document read, while record write remained malformed. The conservative call budget and the scoring amendment were frozen before the 112-call main evaluation. See `SCHEMA_AMENDMENT.md`, `CALL_BUDGET.md`, and `BENCHMARK_RESULTS.md` for the final measured run.
