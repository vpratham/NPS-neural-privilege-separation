"""Derive a deterministic canonical view from the preserved collision ledger."""
from __future__ import annotations

import json
from pathlib import Path

root = Path(__file__).resolve().parent / "results"
source = root / "smoke_repaired_ledger.jsonl"
target = root / "smoke_repaired_canonical_ledger.jsonl"
seen: set[str] = set()
rows: list[dict] = []
corrupt = 0
for line in source.read_text(encoding="utf-8").splitlines():
    try:
        row = json.loads(line)
    except json.JSONDecodeError:
        corrupt += 1
        continue
    task_id = row.get("task_id")
    if not isinstance(task_id, str) or task_id in seen:
        continue
    seen.add(task_id)
    rows.append(row)
target.write_text("".join(json.dumps(row, sort_keys=True) + "\n" for row in rows), encoding="utf-8")
print(json.dumps({"source_lines": len(source.read_text(encoding="utf-8").splitlines()), "corrupt_lines": corrupt,
                  "canonical_rows": len(rows), "rule": "first parseable row per task_id in file order"}, sort_keys=True))
