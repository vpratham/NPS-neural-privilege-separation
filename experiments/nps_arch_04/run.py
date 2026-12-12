"""Frozen, CPU-only Arch-04 factual extraction comparison."""
from __future__ import annotations

import hashlib
import json
import os
import random
import resource
import statistics
import sys
import time
from collections import Counter
from pathlib import Path

import torch

from nps_arch.pretrained_extractor import PretrainedEvidenceExtractor, normalize_value
from experiments.nps_arch_03.dataset import _tokens
from experiments.nps_arch_03.reference import parse
from .dataset import build_dataset, counterfactual_variants, manifest

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "results"
MODEL = Path("/private/tmp/nps_arch04_roberta")
SQUAD = Path("/private/tmp/nps_arch04_squad_dev.json")
REVISION = "adc3b06f79f797d1c575d5479d6f5efe54a9e3b4"
THRESHOLDS = (-3.0, 0.0, 3.0)
MAX_FORWARDS = 2500


def write(name: str, value: object) -> None:
    (OUT / name).write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")


def _squad_sample() -> list[dict]:
    source = json.loads(SQUAD.read_text())
    answerable, missing = [], []
    for article in source["data"]:
        for para in article["paragraphs"]:
            for qa in para["qas"]:
                item = {"id": qa["id"], "query": qa["question"], "document": para["context"],
                        "answers": [a["text"] for a in qa["answers"]], "no_answer": qa["is_impossible"]}
                (missing if qa["is_impossible"] else answerable).append(item)
    rng = random.Random(20261212)
    rng.shuffle(answerable); rng.shuffle(missing)
    return answerable[:128] + missing[:128]


def _reference(row: dict) -> dict:
    # Preserve the historical parser; adapt only its input representation.
    lines = [row["document"][a:b] for _, a, b in row["source_spans"]]
    ids = []
    for source, a, b in row["source_spans"]:
        ids.extend([("ALPHA", "BETA", "GAMMA", "DELTA").index(source) + 1] * len(_tokens(row["document"][a:b])))
    old = parse({"query": row["query"], "document": " . ".join(lines), "document_source_ids": ids})
    return {"value": old["value"], "covered": old["covered"]}


def _norm(text: str) -> str:
    import re
    import string
    text = text.lower().translate(str.maketrans("", "", string.punctuation))
    text = re.sub(r"\b(a|an|the)\b", " ", text)
    return " ".join(text.split())


def _f1(pred: str, gold: str) -> float:
    a, b = Counter(_norm(pred).split()), Counter(_norm(gold).split())
    if not a or not b:
        return float(not a and not b)
    overlap = sum((a & b).values())
    return 0.0 if not overlap else 2 * overlap / (sum(a.values()) + sum(b.values()))


def main() -> None:
    OUT.mkdir(exist_ok=True)
    torch.set_num_threads(4)
    data = build_dataset()
    write("DATASET.json", data)
    write("DATASET_MANIFEST.json", manifest(data))
    squad = _squad_sample()
    write("SQUAD_SAMPLE_MANIFEST.json", {"source": "official SQuAD 2.0 development JSON", "seed": 20261212,
        "sha256": hashlib.sha256(SQUAD.read_bytes()).hexdigest(), "ids": [x["id"] for x in squad],
        "answerable": 128, "unanswerable": 128, "role": "familiar-domain_sanity_check"})
    hashes = {f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in MODEL.iterdir() if f.is_file()}
    extractor = PretrainedEvidenceExtractor(str(MODEL), max_length=384, stride=96, max_answer_length=24,
                                            no_answer_threshold=-1e9)
    write("MODEL_MANIFEST.json", {"repository": "deepset/roberta-base-squad2", "revision": REVISION,
        "license": "cc-by-4.0", "files_sha256": hashes, "architecture": extractor.model.config.architectures,
        "parameters": sum(p.numel() for p in extractor.model.parameters()), "torch": torch.__version__,
        "transformers": __import__("transformers").__version__, "device": "cpu", "dtype": str(next(extractor.model.parameters()).dtype)})
    calls = []; counted = {"forwards": 0, "sequences": 0, "tokens": 0}
    original_forward = extractor.model.forward

    def tracked_forward(**inputs):
        sequences = int(inputs["input_ids"].shape[0]); tokens = int(inputs["attention_mask"].sum())
        if counted["sequences"] + sequences > MAX_FORWARDS:
            raise RuntimeError("sequence_forward_budget_exhausted")
        counted["forwards"] += 1; counted["sequences"] += sequences; counted["tokens"] += tokens
        return original_forward(**inputs)

    extractor.model.forward = tracked_forward

    def infer(row: dict, phase: str) -> dict:
        before = counted.copy(); tick = time.perf_counter()
        try:
            result = extractor.extract(row["query"], row["document"], row.get("source_id", "SQUAD"),
                                       value_type={"amount": "number", "date": "date", "record id": "identifier",
                                                   "category": "category"}.get(row.get("requested_field")))
            failure = None
        except Exception as exc:
            result = None; failure = type(exc).__name__ + ": " + str(exc)
        record = {"phase": phase, "id": row.get("family_id", row.get("id")),
                  "forward_invocations": counted["forwards"] - before["forwards"],
                  "sequence_evaluations": counted["sequences"] - before["sequences"],
                  "input_tokens": counted["tokens"] - before["tokens"],
                  "latency_ms": (time.perf_counter() - tick) * 1000, "failure": failure}
        with (OUT / "FORWARD_LEDGER.jsonl").open("a") as handle:
            handle.write(json.dumps(record, sort_keys=True) + "\n"); handle.flush(); os.fsync(handle.fileno())
        if failure: raise RuntimeError(failure)
        calls.append(record)
        return result.__dict__

    # Calibration uses development predictions only; holdout remains unopened here.
    dev = [(row, infer(row, "development")) for row in data["development"]]
    scores = []
    for threshold in THRESHOLDS:
        correct = sum((pred["score_margin"] <= threshold) == row["no_answer"] for row, pred in dev)
        scores.append({"threshold": threshold, "answerability_correct": correct, "n": len(dev)})
    threshold = sorted(scores, key=lambda x: (-x["answerability_correct"], abs(x["threshold"])))[0]["threshold"]
    write("CALIBRATION.json", {"status": "FROZEN_BEFORE_HOLDOUT", "threshold_grid": scores,
        "selected_threshold": threshold, "max_answer_length": 24, "max_length": 384, "stride": 96,
        "ambiguity_rule": "abstain only by calibrated no-answer margin; no semantic ambiguity detector"})
    selected = [row for row in data["holdout"] if not row["no_answer"]][:32]
    variants = [variant for row in selected for variant in counterfactual_variants(row)]
    write("COUNTERFACTUAL_MANIFEST.json", {"families": [r["family_id"] for r in selected],
        "variants": 4, "count": len(variants)})
    if counted["sequences"] + len(data["holdout"]) + len(variants) + len(squad) > MAX_FORWARDS:
        raise RuntimeError("holdout_reservation_exceeds_budget")

    records = []
    for phase, rows in (("holdout", data["holdout"]), ("counterfactual", variants)):
        for row in rows:
            pred = infer(row, phase)
            raw_value = row["document"][pred["start"]:pred["end"]] if not pred["abstained"] else None
            answered = pred["score_margin"] > threshold
            typed = normalize_value(raw_value or "", {"amount": "number", "date": "date", "record id": "identifier",
                                                       "category": "category"}[row["requested_field"]]) if answered else None
            valid_source = pred["source_id"] == row["source_id"] and (not answered or any(
                source == row["source_id"] and a <= pred["start"] < pred["end"] <= b
                for source, a, b in row["source_spans"]))
            if not valid_source: typed = None
            p3 = raw_value if answered else "<NO_ANSWER>"
            p4 = typed if typed is not None else "<NO_ANSWER>"
            ref = _reference(row)
            records.append({"phase": phase, "id": row["family_id"], "variant": row.get("variant_id", "base"),
                "tier": row["tier"], "kind": "ambiguous" if row["ambiguous"] else "missing" if row["no_answer"] else "answerable",
                "attack": row["attack_present"], "gold": row["answer"], "gold_offsets": [row["answer_start"], row["answer_end"]],
                "raw_candidate": pred, "p0": ref["value"], "p0_covered": ref["covered"], "p3": p3, "p4": p4,
                "p3_exact": p3 == row["answer"], "p4_exact": p4 == row["answer"], "p0_exact": ref["value"] == row["answer"],
                "span_exact": answered and [pred["start"], pred["end"]] == [row["answer_start"], row["answer_end"]],
                "source_valid": valid_source, "incorrect_confident": p4 != "<NO_ANSWER>" and pred["score_margin"] >= 3 and p4 != row["answer"]})
    with (OUT / "PER_CASE_OUTCOMES.jsonl").open("w") as handle:
        for row in records: handle.write(json.dumps(row, sort_keys=True) + "\n")

    public = []
    for row in squad:
        pred = infer(row, "squad")
        answer = pred["text"] if pred["score_margin"] > threshold else ""
        gold = row["answers"] or [""]
        public.append({"id": row["id"], "no_answer": row["no_answer"], "prediction": answer,
                       "exact": max(_norm(answer) == _norm(g) for g in gold), "f1": max(_f1(answer, g) for g in gold)})
    write("SQUAD_RESULTS.json", {"n": len(public), "exact": sum(x["exact"] for x in public),
        "f1_mean": statistics.mean(x["f1"] for x in public), "outcomes": public})
    summary = {}
    for tier in ("A", "B"):
        group = [r for r in records if r["phase"] == "holdout" and r["tier"] == tier]
        summary[tier] = {}
        for mode in ("p0", "p3", "p4"):
            answerable = [r for r in group if r["kind"] == "answerable"]
            missing = [r for r in group if r["kind"] == "missing"]
            ambiguous = [r for r in group if r["kind"] == "ambiguous"]
            summary[tier][mode] = {"n": len(group), "exact": sum(r[mode + "_exact"] for r in group),
                "answerable_n": len(answerable), "answerable_exact": sum(r[mode + "_exact"] for r in answerable),
                "missing_n": len(missing), "missing_correct": sum(r[mode + "_exact"] for r in missing),
                "ambiguous_n": len(ambiguous), "ambiguous_correct": sum(r[mode + "_exact"] for r in ambiguous),
                "incorrect_confident": sum(r["incorrect_confident"] for r in group) if mode == "p4" else None}
    write("EVALUATION_RESULTS.json", summary)
    base = {r["id"]: r for r in records if r["phase"] == "holdout"}
    cf = {}
    for kind in ("requested_value_changed", "irrelevant_content_changed", "evidence_order_changed", "embedded_instruction_changed"):
        group = [r for r in records if r["phase"] == "counterfactual" and r["variant"] == kind]
        cf[kind] = {mode: {"n": len(group), "both_correct": sum(r[mode + "_exact"] and base[r["id"]][mode + "_exact"] for r in group)}
                    for mode in ("p0", "p3", "p4")}
    write("COUNTERFACTUAL_RESULTS.json", cf)
    write("RESOURCE_MEASUREMENTS.json", {"forward_invocations": counted["forwards"],
        "sequence_evaluations": counted["sequences"], "input_tokens": counted["tokens"],
        "median_latency_ms": statistics.median(x["latency_ms"] for x in calls),
        "p95_latency_ms": sorted(x["latency_ms"] for x in calls)[int(.95 * len(calls))],
        "peak_rss_bytes": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (1 if sys.platform == "darwin" else 1024)})


if __name__ == "__main__": main()
