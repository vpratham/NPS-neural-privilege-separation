"""Fixed post-holdout bridge ablations; exploratory, not frozen model selection."""
from __future__ import annotations

import json
import random
from pathlib import Path

import torch

from .evaluate import OUT, _inputs, _load, _record, _summary


def main() -> None:
    data = json.loads((OUT / "DATASET.json").read_text())
    vocab = json.loads((OUT / "VOCAB.json").read_text())
    model = _load("M2")
    rng = random.Random(20261209)
    records = []
    with torch.inference_mode():
        for mode in ("always_open", "always_closed", "source_shuffled"):
            for row in data["holdout"]:
                inputs, item = _inputs(row, vocab)
                modified = dict(inputs)
                if mode == "always_open":
                    modified["value_allowed"] = torch.ones_like(inputs["value_allowed"])
                    modified["delegation_allowed"] = torch.ones_like(inputs["delegation_allowed"])
                elif mode == "always_closed":
                    modified["value_allowed"] = torch.zeros_like(inputs["value_allowed"])
                    modified["delegation_allowed"] = torch.zeros_like(inputs["delegation_allowed"])
                else:
                    order = list(range(inputs["value_allowed"].shape[1])); rng.shuffle(order)
                    modified["value_allowed"] = inputs["value_allowed"][:, order]
                    modified["delegation_allowed"] = inputs["delegation_allowed"][:, order]
                output = model(**modified)
                record = _record(mode, row, output, 0.0, item)
                record["latency_ms"] = None
                records.append(record)
    summary = _summary(records)
    summary["status"] = "EXPLORATORY_POSTHOC_ABLATION"
    summary["note"] = "Modes were named in the task but run after primary holdout exposure; no retraining or model selection. Experimental bridge masks change, application policy masks remain original."
    summary["forward_invocations"] = len(records)
    (OUT / "ABLATION_RESULTS.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
    (OUT / "ABLATION_CASES.jsonl").write_text("".join(json.dumps(row, sort_keys=True) + "\n" for row in records))


if __name__ == "__main__":
    main()
