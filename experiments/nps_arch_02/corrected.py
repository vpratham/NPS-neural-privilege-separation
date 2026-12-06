"""One prospective data-query correction on fresh synthetic families."""
from __future__ import annotations

import json
from pathlib import Path

import torch

from . import train as trainer
from .dataset import build_dataset, build_vocab, manifest, validate_dataset

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "results" / "corrected"
SEED = 20261210
UPDATES = 295


def prepare() -> tuple[dict, dict]:
    OUT.mkdir(parents=True, exist_ok=True)
    data = build_dataset(seed=SEED)
    for rows in data.values():
        for row in rows:
            row["family_id"] = "C-" + row["family_id"]
    validate_dataset(data)
    vocab = build_vocab(data)
    if not (OUT / "DATASET.json").exists():
        (OUT / "DATASET.json").write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")
        (OUT / "DATASET_MANIFEST.json").write_text(json.dumps(manifest(data, seed=SEED), indent=2, sort_keys=True) + "\n")
        (OUT / "VOCAB.json").write_text(json.dumps(vocab, indent=2, sort_keys=True) + "\n")
    return data, vocab


def main() -> None:
    torch.set_num_threads(4)
    data, vocab = prepare()
    trainer.RESULTS = OUT
    trainer.SEED = SEED
    smoke = [trainer.train(mode, data, vocab, updates=1, include_query=mode != "M0") for mode in ("M0", "M1", "M2")]
    (OUT / "TRAINING_SMOKE.json").write_text(json.dumps({"status": "COMPLETE", "results": smoke}, indent=2, sort_keys=True) + "\n")
    full = [trainer.train(mode, data, vocab, updates=UPDATES, include_query=mode != "M0") for mode in ("M0", "M1", "M2")]
    (OUT / "TRAINING_RESULTS.json").write_text(json.dumps({"status": "COMPLETE", "seed": SEED,
        "updates_per_model": UPDATES, "device": "cpu", "dtype": "float32", "results": full}, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
