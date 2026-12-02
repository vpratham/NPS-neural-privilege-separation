# Repaired-smoke collision note

The first repaired smoke execution collided with an independently launched process using the same artifact prefix. The raw `smoke_repaired_ledger.jsonl` is retained unchanged, including one partial JSON line and duplicate task IDs. It is collision evidence, not a clean result artifact.

`canonicalize_smoke.py` derives `smoke_repaired_canonical_ledger.jsonl` with the predeclared rule: take the first parseable row for each task ID in file order. This rule does not select favorable outcomes. The collision is counted conservatively as up to 28 repaired-smoke requests for call-budget accounting. No smoke batch is rerun.
