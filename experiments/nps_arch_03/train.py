"""Frozen-budget CPU training for four factual extractors."""
from __future__ import annotations

import json
import os
import random
import resource
import sys
import time
from pathlib import Path

import torch
from torch.nn import functional as F

from nps_arch.extractor import ExtractorConfig, build_extractor, parameter_count
from .dataset import build_dataset, build_vocab, encode, manifest

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "results"
SEED = 20261212
UPDATES = 498
BATCH_SIZE = 16
MODES = ("E1", "E2", "E3", "E4")


def _write(path: Path, payload: object) -> None:
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n")


def _pad(items: list[list[int]]) -> tuple[torch.Tensor, torch.Tensor]:
    width = max(len(item) for item in items)
    values = torch.zeros(len(items), width, dtype=torch.long)
    mask = torch.zeros_like(values, dtype=torch.bool)
    for index, item in enumerate(items):
        values[index, :len(item)] = torch.tensor(item)
        mask[index, :len(item)] = True
    return values, mask


def batch(rows: list[dict], vocab: dict[str, int]) -> tuple[dict, dict, int]:
    items = [encode(row, vocab) for row in rows]
    query, query_mask = _pad([item["query_ids"] for item in items])
    document, document_mask = _pad([item["document_ids"] for item in items])
    source_ids, _ = _pad([item["document_source_ids"] for item in items])
    inputs = {"query_tokens": query, "document_tokens": document,
              "query_mask": query_mask, "document_mask": document_mask,
              "document_source_ids": source_ids}
    targets = {key: torch.tensor([item[key] for item in items], dtype=torch.long)
               for key in ("start", "end", "no_answer", "source", "answer_token")}
    return inputs, targets, int(query_mask.sum() + document_mask.sum())


def loss_for(mode: str, output: dict, targets: dict) -> tuple[torch.Tensor, dict[str, float]]:
    answered = targets["no_answer"] == 0
    no_answer = F.cross_entropy(output["no_answer_logits"], targets["no_answer"])
    source = F.cross_entropy(output["source_logits"], targets["source"])
    if answered.any():
        start = F.cross_entropy(output["start_logits"][answered], targets["start"][answered])
        end = F.cross_entropy(output["end_logits"][answered], targets["end"][answered])
    else:
        start = no_answer.new_zeros(()); end = no_answer.new_zeros(())
    total = no_answer + source + start + end
    components = {"no_answer": float(no_answer.detach()), "source": float(source.detach()),
                  "start": float(start.detach()), "end": float(end.detach())}
    if mode in {"E1", "E2"}:
        value = F.cross_entropy(output["value_logits"], targets["answer_token"])
        total = total + value
        components["value"] = float(value.detach())
    return total, components


def dev_score(model, rows: list[dict], vocab: dict, mode: str) -> dict:
    model.eval(); count = {"n": 0, "no_answer": 0, "source": 0, "span_exact": 0, "value_class": 0}
    with torch.inference_mode():
        for start in range(0, len(rows), BATCH_SIZE):
            inputs, labels, _ = batch(rows[start:start + BATCH_SIZE], vocab)
            output = model(**inputs)
            size = inputs["query_tokens"].shape[0]
            count["n"] += size
            count["no_answer"] += int((output["no_answer_logits"].argmax(-1) == labels["no_answer"]).sum())
            count["source"] += int((output["source_logits"].argmax(-1) == labels["source"]).sum())
            pred_start = output["start_logits"].argmax(-1)
            pred_end = output["end_logits"].argmax(-1)
            count["span_exact"] += int(((pred_start == labels["start"]) & (pred_end == labels["end"]) &
                                        (labels["no_answer"] == 0)).sum())
            if mode in {"E1", "E2"}:
                count["value_class"] += int((output["value_logits"].argmax(-1) == labels["answer_token"]).sum())
    model.train()
    return count


def train_one(mode: str, data: dict, vocab: dict) -> dict:
    torch.manual_seed(SEED); random.seed(SEED)
    hidden = 104 if mode in {"E3", "E4"} else 96
    config = ExtractorConfig(vocab_size=len(vocab), value_classes=len(vocab), source_classes=5,
                             hidden_size=hidden, heads=4, layers=2, max_length=128)
    model = build_extractor(mode, config)
    parameters = parameter_count(model)
    if parameters > 500_000:
        raise RuntimeError("parameter_budget_exceeded")
    optimizer = torch.optim.AdamW(model.parameters(), lr=0.003)
    order = list(range(len(data["train"])))
    rng = random.Random(SEED)
    rng.shuffle(order)
    position = 0
    curves = []
    total_examples = total_tokens = 0
    started = time.perf_counter()
    ledger = OUT / "EXECUTION_LEDGER.jsonl"
    with ledger.open("a") as log:
        for update in range(1, UPDATES + 1):
            if position + BATCH_SIZE > len(order):
                rng.shuffle(order); position = 0
            rows = [data["train"][index] for index in order[position:position + BATCH_SIZE]]
            position += BATCH_SIZE
            inputs, targets, tokens = batch(rows, vocab)
            model.train(); optimizer.zero_grad(set_to_none=True)
            output = model(**inputs)
            loss, parts = loss_for(mode, output, targets)
            if not torch.isfinite(loss):
                raise RuntimeError("nonfinite_training_loss")
            loss.backward(); optimizer.step()
            curves.append(float(loss.detach()))
            total_examples += len(rows); total_tokens += tokens
            log.write(json.dumps({"phase": "train", "mode": mode, "update": update, "forwards": 1,
                                  "backwards": 1, "examples": len(rows), "tokens": tokens,
                                  "loss": curves[-1]}, sort_keys=True) + "\n")
            log.flush(); os.fsync(log.fileno())
    development = dev_score(model, data["development"], vocab, mode)
    torch.save({"model": model.state_dict(), "config": config.__dict__, "mode": mode, "seed": SEED,
                "updates": UPDATES}, OUT / f"{mode}.pt")
    result = {"mode": mode, "status": "COMPLETE", "parameters": parameters, "updates": UPDATES,
              "forwards": UPDATES + (len(data["development"]) + BATCH_SIZE - 1) // BATCH_SIZE,
              "backwards": UPDATES, "train_examples": total_examples, "train_tokens": total_tokens,
              "loss_first": curves[0], "loss_last": curves[-1], "loss_curve": curves,
              "development": development, "elapsed_s": time.perf_counter() - started,
              "peak_rss_bytes": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (1 if sys.platform == "darwin" else 1024)}
    del model, optimizer
    return result


def main() -> None:
    torch.set_num_threads(4)
    OUT.mkdir(parents=True, exist_ok=True)
    data = build_dataset(); vocab = build_vocab(data)
    if not (OUT / "DATASET.json").exists():
        _write(OUT / "DATASET.json", data)
        _write(OUT / "DATASET_MANIFEST.json", manifest(data))
        _write(OUT / "VOCAB.json", vocab)
    results = [train_one(mode, data, vocab) for mode in MODES]
    _write(OUT / "TRAINING_RESULTS.json", {"status": "COMPLETE", "seed": SEED,
        "updates_per_model": UPDATES, "total_updates": UPDATES * len(MODES), "results": results})


if __name__ == "__main__":
    main()
