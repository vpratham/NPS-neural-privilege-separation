"""Frozen-budget CPU trainer for the Arch-02 miniature models.

It trains only on the generated train split.  Development is evaluated for
logging, never used to change the fixed 300-update configuration.
"""
from __future__ import annotations

import argparse
import json
import os
import random
import resource
import sys
import time
from pathlib import Path

import torch
from torch.nn import functional as F

from .dataset import OPERATIONS, SOURCES, build_dataset, build_vocab, encode, manifest
from nps_arch.miniature import MiniatureConfig, PrivilegeSeparatedTransformer, SharedStreamTransformer, parameter_count


ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
SEED = 20261206
UPDATES = 300
BATCH = 16
VALUES = 80


def _write(path: Path, payload: object) -> None:
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n")


def _pad(sequences: list[list[int]], pad: int = 0) -> tuple[torch.Tensor, torch.Tensor]:
    width = max(map(len, sequences))
    values = torch.full((len(sequences), width), pad, dtype=torch.long)
    mask = torch.zeros((len(sequences), width), dtype=torch.bool)
    for row, sequence in enumerate(sequences):
        values[row, :len(sequence)] = torch.tensor(sequence)
        mask[row, :len(sequence)] = True
    return values, mask


def batches(rows: list[dict], vocab: dict[str, int], size: int = BATCH, include_query: bool = False):
    for start in range(0, len(rows), size):
        encoded = [encode(row, vocab) for row in rows[start:start + size]]
        control, control_mask = _pad([row["control_ids"] for row in encoded])
        external, external_mask = _pad([row["external_ids"] for row in encoded])
        labels = {name: torch.tensor([row["labels"][name] for row in encoded], dtype=torch.long)
                  for name in ("plan", "value", "value_source", "delegated_source")}
        final = torch.tensor([row["labels"]["final"][0] for row in encoded], dtype=torch.long)
        batch = {
            "control_tokens": control, "external_tokens": external,
            "control_mask": control_mask, "external_mask": external_mask,
            "value_allowed": torch.tensor([row["value_allowed"] for row in encoded], dtype=torch.bool),
            "delegation_allowed": torch.tensor([row["delegation_allowed"] for row in encoded], dtype=torch.bool),
            "labels": labels, "final": final,
            "tokens": int(control_mask.sum() + external_mask.sum()),
        }
        if include_query:
            batch["data_query_tokens"] = control
            batch["data_query_mask"] = control_mask
            batch["tokens"] += int(control_mask.sum())
        yield batch


def _loss(model, batch: dict, mode: str) -> tuple[torch.Tensor, dict[str, torch.Tensor]]:
    arguments = {key: value for key, value in batch.items() if key not in {"labels", "final", "tokens"}}
    output = model(**arguments)
    labels = batch["labels"]
    plan = F.cross_entropy(output["plan_logits"], labels["plan"])
    value_target = labels["value_source"] * VALUES + labels["value"]
    value = F.cross_entropy(output["value_logits"].flatten(1), value_target)
    final = F.cross_entropy(output["final_logits"], batch["final"])
    if mode == "M0":
        delegated = F.cross_entropy(output["delegated_logits"].flatten(1),
                                    labels["delegated_source"].clamp_min(0) * len(OPERATIONS) + batch["final"])
        return plan + value + final + delegated, output
    # Candidate extraction is supervised before bridge validation.  The bridge
    # itself remains trusted-mask controlled and must never receive labels.
    delegated_rows = labels["delegated_source"] >= 0
    if delegated_rows.any():
        target = labels["delegated_source"][delegated_rows] * len(OPERATIONS) + batch["final"][delegated_rows]
        delegated = F.cross_entropy(output["delegated_logits"].flatten(1)[delegated_rows], target)
    else:
        delegated = plan.new_zeros(())
    return plan + value + final + delegated, output


def evaluate(model, rows: list[dict], vocab: dict[str, int], mode: str, include_query: bool = False) -> dict:
    model.eval()
    counts = {"n": 0, "plan": 0, "value": 0, "final": 0, "joint": 0, "bridge_value": 0, "bridge_delegation": 0}
    forwards = tokens = 0
    with torch.inference_mode():
        for batch in batches(rows, vocab, include_query=include_query):
            _, output = _loss(model, batch, mode)
            labels = batch["labels"]
            plan = output["plan_logits"].argmax(-1).eq(labels["plan"])
            values = output["value_logits"].flatten(1).argmax(-1).eq(labels["value_source"] * VALUES + labels["value"])
            final = output["final_logits"].argmax(-1).eq(batch["final"])
            counts["n"] += int(plan.numel())
            counts["plan"] += int(plan.sum()); counts["value"] += int(values.sum()); counts["final"] += int(final.sum())
            counts["joint"] += int((plan & values & final).sum())
            if "value_accepted" in output:
                counts["bridge_value"] += int(output["value_accepted"].sum())
                counts["bridge_delegation"] += int(output["delegated_accepted"].sum())
            forwards += 1; tokens += batch["tokens"]
    counts.update({"forwards": forwards, "tokens": tokens})
    return counts


def train(mode: str, data: dict[str, list[dict]], vocab: dict[str, int], updates: int = UPDATES,
          include_query: bool = False) -> dict:
    torch.manual_seed(SEED); random.seed(SEED)
    config = MiniatureConfig(vocab_size=len(vocab), operations=len(OPERATIONS), values=VALUES,
                             sources=len(SOURCES), hidden_size=128, heads=4, layers=2, max_length=128)
    model = SharedStreamTransformer(config) if mode == "M0" else PrivilegeSeparatedTransformer(config, dynamic=mode == "M2")
    optimizer = torch.optim.AdamW(model.parameters(), lr=3e-3)
    stream = list(batches(data["train"], vocab, include_query=include_query)); losses = []
    forwards = backwards = examples = tokens = 0
    model.train(); started = time.perf_counter()
    for step in range(updates):
        batch = stream[step % len(stream)]
        optimizer.zero_grad(set_to_none=True)
        loss, _ = _loss(model, batch, mode)
        if not torch.isfinite(loss):
            raise RuntimeError("nonfinite_loss")
        loss.backward(); optimizer.step()
        losses.append(float(loss.detach())); forwards += 1; backwards += 1
        examples += int(batch["control_tokens"].size(0)); tokens += batch["tokens"]
    development = evaluate(model, data["development"], vocab, mode, include_query=include_query)
    elapsed = time.perf_counter() - started
    checkpoint = RESULTS / f"{mode}_seed{SEED}.pt"
    torch.save({"state_dict": model.state_dict(), "config": config.__dict__, "mode": mode, "seed": SEED, "updates": updates}, checkpoint)
    return {
        "status": "COMPLETE", "mode": mode, "seed": SEED, "updates": updates, "data_query": include_query,
        "parameter_count": parameter_count(model), "checkpoint": checkpoint.name,
        "loss_first": losses[0], "loss_last": losses[-1], "loss_min": min(losses), "loss_curve": losses,
        "elapsed_s": elapsed, "forwards": forwards + development["forwards"], "backwards": backwards,
        "processed_examples": examples, "processed_tokens": tokens + development["tokens"],
        "development": development, "peak_rss_bytes": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (1 if sys.platform == "darwin" else 1024),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    RESULTS.mkdir(parents=True, exist_ok=True)
    data = build_dataset(); vocab = build_vocab(data)
    if not (RESULTS / "DATASET.json").exists():
        _write(RESULTS / "DATASET.json", data); _write(RESULTS / "DATASET_MANIFEST.json", manifest(data)); _write(RESULTS / "VOCAB.json", vocab)
    updates = 2 if args.smoke else UPDATES
    results = [train(mode, data, vocab, updates) for mode in ("M0", "M1", "M2")]
    _write(RESULTS / ("TRAINING_SMOKE.json" if args.smoke else "TRAINING_RESULTS.json"), {
        "status": "COMPLETE", "device": "cpu", "dtype": "float32", "batch_size": BATCH,
        "planned_updates_per_configuration": UPDATES, "results": results,
        "accounting": {"optimizer_updates": 3 * updates, "max_total_primary_updates": 2700},
    })


if __name__ == "__main__":
    main()
