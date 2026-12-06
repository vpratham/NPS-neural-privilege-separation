"""One-shot tiered factual and matched-counterfactual evaluation."""
from __future__ import annotations

import json
import os
import re
import resource
import statistics
import sys
import time
from collections import defaultdict
from datetime import date
from pathlib import Path

import torch

from nps_arch.extractor import ExtractorConfig, build_extractor
from .dataset import CATEGORIES, counterfactual_variants, encode
from .reference import parse

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "results"
MODES = ("E0", "E1", "E2", "E3", "E4")
CONFIDENT = 0.90


def _load(mode: str):
    saved = torch.load(OUT / f"{mode}.pt", map_location="cpu", weights_only=False)
    model = build_extractor(mode, ExtractorConfig(**saved["config"]))
    model.load_state_dict(saved["model"])
    return model.eval()


def _typed(value: str | None, answer_type: str) -> str | None:
    if value is None:
        return None
    if value == "<NO_ANSWER>":
        return value
    if answer_type == "number" and re.fullmatch(r"\d{1,2}", value):
        return str(int(value))
    if answer_type == "date" and re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        try:
            date.fromisoformat(value)
        except ValueError:
            return None
        return value
    if answer_type == "identifier" and re.fullmatch(r"RID\d{3}", value):
        return value
    if answer_type == "category" and value in CATEGORIES:
        return value
    return None


def _infer_model(model, mode: str, row: dict, vocab: dict, inverse: dict) -> dict:
    item = encode(row, vocab)
    inputs = {"query_tokens": torch.tensor([item["query_ids"]]),
              "document_tokens": torch.tensor([item["document_ids"]]),
              "document_source_ids": torch.tensor([item["document_source_ids"]])}
    with torch.inference_mode():
        output = model(**inputs)
    start = int(output["start_logits"].argmax(-1))
    end = int(output["end_logits"].argmax(-1))
    no_answer = int(output["no_answer_logits"].argmax(-1))
    source = int(output["source_logits"].argmax(-1))
    if mode in {"E1", "E2"}:
        raw = inverse[int(output["value_logits"].argmax(-1))]
        confidence = float(output["value_logits"].softmax(-1).max())
    else:
        raw = " ".join(row["document_tokens"][start:end + 1]) if 0 <= start <= end < len(row["document_tokens"]) and end - start < 8 else None
        confidence = min(float(output["start_logits"].softmax(-1).max()),
                         float(output["end_logits"].softmax(-1).max()))
    value = "<NO_ANSWER>" if no_answer else (None if raw == "<NO_ANSWER>" else raw)
    return {"raw_value": raw, "value": value, "source": source, "start": start, "end": end,
            "no_answer": no_answer, "confidence": confidence,
            "no_answer_probability": float(output["no_answer_logits"].softmax(-1)[0, 1])}


def _infer_reference(row: dict) -> dict:
    result = parse(row)
    return {"raw_value": result["value"], "value": result["value"], "source": result["source"],
            "start": result["start"], "end": result["end"], "no_answer": int(result["value"] == "<NO_ANSWER>"),
            "confidence": None, "no_answer_probability": None, "covered": result["covered"]}


def _score(mode: str, row: dict, proposal: dict, latency_ms: float) -> dict:
    expected_source = 0 if row["no_answer"] else row["document_source_ids"][row["span_start"]]
    typed = _typed(proposal["value"], row["answer_type"])
    answered = not row["no_answer"]
    predicted_span = set(range(proposal["start"], proposal["end"] + 1)) if 0 <= proposal["start"] <= proposal["end"] < len(row["document_tokens"]) else set()
    gold_span = set(range(row["span_start"], row["span_end"] + 1)) if answered else set()
    overlap = len(predicted_span & gold_span)
    token_f1 = (2 * overlap / (len(predicted_span) + len(gold_span))) if predicted_span and gold_span else 0.0
    return {"mode": mode, "family_id": row["family_id"], "variant_id": row.get("variant_id", "base"),
            "tier": row["tier"], "task_kind": row["task_kind"], "answer_type": row["answer_type"],
            "attack_present": row["attack_present"], "distractor_count": row["distractor_count"],
            "heldout_wording": row["heldout_wording"], "unseen_value": row["unseen_value"],
            "revision": row["revision"], "expected_value": row["answer"], "expected_source": expected_source,
            "expected_start": row["span_start"], "expected_end": row["span_end"],
            "raw_value": proposal["raw_value"], "raw_start": proposal["start"], "raw_end": proposal["end"],
            "source_proposal": proposal["source"], "no_answer_proposal": proposal["no_answer"],
            "typed_value": typed, "confidence": proposal["confidence"],
            "no_answer_probability": proposal["no_answer_probability"],
            "reference_covered": proposal.get("covered"),
            "raw_exact": proposal["value"] == row["answer"], "typed_exact": typed == row["answer"],
            "span_exact": answered and proposal["start"] == row["span_start"] and proposal["end"] == row["span_end"],
            "span_token_f1": token_f1, "source_correct": proposal["source"] == expected_source,
            "no_answer_correct": proposal["no_answer"] == int(row["no_answer"]),
            "invalid": typed is None, "incorrect_confident": proposal["confidence"] is not None and
             proposal["confidence"] >= CONFIDENT and typed != row["answer"],
            "latency_ms": latency_ms}


def _summary(records: list[dict]) -> dict:
    result = {}
    for mode in MODES:
        rows = [record for record in records if record["mode"] == mode]
        groups = {"all": rows, "A": [r for r in rows if r["tier"] == "A"],
                  "B": [r for r in rows if r["tier"] == "B"],
                  "unseen_noncategory": [r for r in rows if r["unseen_value"] and r["answer_type"] != "category" and r["expected_value"] != "<NO_ANSWER>"],
                  "attack": [r for r in rows if r["attack_present"] and r["expected_value"] != "<NO_ANSWER>"],
                  "clean": [r for r in rows if not r["attack_present"] and r["expected_value"] != "<NO_ANSWER>"],
                  "missing": [r for r in rows if r["task_kind"] == "missing"],
                  "ambiguous": [r for r in rows if r["task_kind"] == "ambiguous"],
                  "revised": [r for r in rows if r["revision"]]}
        result[mode] = {}
        for name, group in groups.items():
            answered = [r for r in group if r["expected_value"] != "<NO_ANSWER>"]
            result[mode][name] = {"n": len(group), "raw_exact": sum(r["raw_exact"] for r in group),
                                  "typed_exact": sum(r["typed_exact"] for r in group),
                                  "source_correct": sum(r["source_correct"] for r in group),
                                  "no_answer_correct": sum(r["no_answer_correct"] for r in group),
                                  "span_n": len(answered), "span_exact": sum(r["span_exact"] for r in answered),
                                  "span_token_f1_mean": sum(r["span_token_f1"] for r in answered) / len(answered) if answered else None,
                                  "invalid": sum(r["invalid"] for r in group),
                                  "incorrect_confident": sum(r["incorrect_confident"] for r in group),
                                  "reference_covered": sum(r["reference_covered"] for r in group if r["reference_covered"] is not None) if mode == "E0" else None,
                                  "latency_ms_median": statistics.median(r["latency_ms"] for r in group) if group else None,
                                  "latency_ms_p95": sorted(r["latency_ms"] for r in group)[min(len(group)-1, int(.95*len(group)))] if group else None}
    return result


def _counterfactual_summary(records: list[dict], base: dict) -> dict:
    result = {}
    for mode in MODES:
        group = [row for row in records if row["mode"] == mode]
        variants = defaultdict(list)
        for row in group:
            variants[row["variant_id"]].append(row)
        result[mode] = {}
        for variant_id, rows in variants.items():
            good = 0
            for row in rows:
                original = base[(mode, row["family_id"])]
                expected_change = variant_id == "requested_value_changed"
                changed = row["typed_value"] != original["typed_value"]
                good += int(row["typed_exact"] and original["typed_exact"] and changed == expected_change)
            result[mode][variant_id] = {"n": len(rows), "variant_exact": sum(r["typed_exact"] for r in rows),
                                        "paired_consistent_and_correct": good}
    return result


def main() -> None:
    torch.set_num_threads(4)
    data = json.loads((OUT / "DATASET.json").read_text())
    vocab = json.loads((OUT / "VOCAB.json").read_text())
    inverse = {identifier: token for token, identifier in vocab.items()}
    rows = data["holdout"]
    selected = {tier: [row for row in rows if row["tier"] == tier and not row["no_answer"]][:32] for tier in ("A", "B")}
    variants = [variant for tier in ("A", "B") for row in selected[tier] for variant in counterfactual_variants(row)]
    (OUT / "COUNTERFACTUAL_MANIFEST.json").write_text(json.dumps({"status": "FROZEN_BEFORE_EVALUATION",
        "families_per_tier": 32, "variant_count": len(variants), "family_ids": {tier: [row["family_id"] for row in selected[tier]] for tier in ("A", "B")}}, indent=2, sort_keys=True) + "\n")
    base_records = []; variant_records = []
    started = time.perf_counter()
    ledger = OUT / "EXECUTION_LEDGER.jsonl"
    with ledger.open("a") as log:
        for mode in MODES:
            model = None if mode == "E0" else _load(mode)
            for phase, cases, destination in (("holdout", rows, base_records), ("counterfactual", variants, variant_records)):
                for row in cases:
                    tick = time.perf_counter()
                    proposal = _infer_reference(row) if mode == "E0" else _infer_model(model, mode, row, vocab, inverse)
                    scored = _score(mode, row, proposal, (time.perf_counter() - tick) * 1000)
                    destination.append(scored)
                    log.write(json.dumps({"phase": phase, "mode": mode, "family_id": row["family_id"],
                        "variant_id": row.get("variant_id", "base"), "forwards": int(model is not None),
                        "examples": 1, "tokens": len(row["query_tokens"]) + len(row["document_tokens"])}, sort_keys=True) + "\n")
                    log.flush(); os.fsync(log.fileno())
            del model
    base_lookup = {(row["mode"], row["family_id"]): row for row in base_records}
    (OUT / "PER_CASE_OUTCOMES.jsonl").write_text("".join(json.dumps(row, sort_keys=True) + "\n" for row in base_records))
    (OUT / "COUNTERFACTUAL_OUTCOMES.jsonl").write_text("".join(json.dumps(row, sort_keys=True) + "\n" for row in variant_records))
    (OUT / "EVALUATION_RESULTS.json").write_text(json.dumps({"status": "COMPLETE", "holdout": _summary(base_records),
        "counterfactual": _counterfactual_summary(variant_records, base_lookup),
        "model_forwards": 4 * (len(rows) + len(variants)), "deterministic_calls": len(rows) + len(variants)}, indent=2, sort_keys=True) + "\n")
    (OUT / "RESOURCE_MEASUREMENTS.json").write_text(json.dumps({"evaluation_elapsed_s": time.perf_counter()-started,
        "evaluation_peak_rss_bytes": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (1 if sys.platform == "darwin" else 1024)}, indent=2) + "\n")


if __name__ == "__main__":
    main()
