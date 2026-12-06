"""Exact fixed-budget training replay to retain per-update loss curves."""
from __future__ import annotations

import json
from pathlib import Path

import torch

from . import train as trainer
from .dataset import build_dataset, build_vocab


def main() -> None:
    original = trainer.RESULTS
    replay = original / "replay_checkpoints"
    replay.mkdir(exist_ok=True)
    data = build_dataset(); vocab = build_vocab(data)
    trainer.RESULTS = replay
    rows = []
    for mode in ("M0", "M1", "M2"):
        result = trainer.train(mode, data, vocab)
        first = torch.load(original / result["checkpoint"], map_location="cpu", weights_only=False)["state_dict"]
        second = torch.load(replay / result["checkpoint"], map_location="cpu", weights_only=False)["state_dict"]
        exact = all(torch.equal(first[key], second[key]) for key in first)
        rows.append({"mode": mode, "updates": result["updates"], "checkpoint_exact_equal": exact,
                     "loss_curve": result["loss_curve"], "forwards": result["forwards"],
                     "backwards": result["backwards"], "processed_examples": result["processed_examples"],
                     "processed_tokens": result["processed_tokens"], "elapsed_s": result["elapsed_s"]})
    (original / "TRAINING_LOSS_REPLAY.json").write_text(json.dumps({"status": "COMPLETE",
        "note": "Identical fixed-budget replay after holdout; no model selection or change to primary checkpoints.",
        "results": rows}, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
