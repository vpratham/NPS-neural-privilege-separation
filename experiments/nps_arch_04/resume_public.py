"""Resume only the public tier after the recorded unequal-window batching failure."""
from __future__ import annotations

import json
import os
import resource
import statistics
import sys
import time

import torch

from nps_arch.pretrained_extractor import PretrainedEvidenceExtractor
from .run import MODEL, OUT, _f1, _norm, _squad_sample, write


def main() -> None:
    torch.set_num_threads(4)
    prior = [json.loads(line) for line in (OUT / "FORWARD_LEDGER.jsonl").read_text().splitlines()]
    if not (OUT / "PER_CASE_OUTCOMES.jsonl").exists() or (OUT / "SQUAD_RESULTS.json").exists():
        raise RuntimeError("resume_requires_completed_synthetic_tiers_and_unfinished_public_tier")
    manifest = json.loads((OUT / "SQUAD_SAMPLE_MANIFEST.json").read_text())
    sample = _squad_sample()
    if [row["id"] for row in sample] != manifest["ids"]:
        raise RuntimeError("public_sample_changed")
    threshold = json.loads((OUT / "CALIBRATION.json").read_text())["selected_threshold"]
    extractor = PretrainedEvidenceExtractor(str(MODEL), max_length=384, stride=96,
                                            max_answer_length=24, no_answer_threshold=-1e9)
    forward = extractor.model.forward
    count = {"forwards": 0, "sequences": sum(row["sequence_evaluations"] for row in prior), "tokens": 0}

    def tracked(**inputs):
        n = int(inputs["input_ids"].size(0))
        if count["sequences"] + n > 2500:
            raise RuntimeError("sequence_forward_budget_exhausted")
        count["forwards"] += 1; count["sequences"] += n
        count["tokens"] += int(inputs["attention_mask"].sum())
        return forward(**inputs)

    extractor.model.forward = tracked
    outcomes = []
    for row in sample:
        before = count.copy(); tick = time.perf_counter(); error = None
        try:
            pred = extractor.extract(row["query"], row["document"], "SQUAD")
        except Exception as exc:
            error = type(exc).__name__ + ": " + str(exc)
        with (OUT / "FORWARD_LEDGER.jsonl").open("a") as handle:
            handle.write(json.dumps({"phase": "squad_resume", "id": row["id"], "failure": error,
                "forward_invocations": count["forwards"] - before["forwards"],
                "sequence_evaluations": count["sequences"] - before["sequences"],
                "input_tokens": count["tokens"] - before["tokens"],
                "latency_ms": (time.perf_counter() - tick) * 1000}, sort_keys=True) + "\n")
            handle.flush(); os.fsync(handle.fileno())
        if error: raise RuntimeError(error)
        answer = pred.text if pred.score_margin > threshold else ""
        gold = row["answers"] or [""]
        outcomes.append({"id": row["id"], "no_answer": row["no_answer"], "prediction": answer,
                         "exact": max(_norm(answer) == _norm(g) for g in gold),
                         "f1": max(_f1(answer, g) for g in gold)})
    write("SQUAD_RESULTS.json", {"n": len(outcomes), "exact": sum(x["exact"] for x in outcomes),
        "f1_mean": statistics.mean(x["f1"] for x in outcomes), "outcomes": outcomes})
    entries = [json.loads(line) for line in (OUT / "FORWARD_LEDGER.jsonl").read_text().splitlines()]
    latencies = [row["latency_ms"] for row in entries if not row["failure"]]
    write("RESOURCE_MEASUREMENTS.json", {"forward_invocations": sum(row["forward_invocations"] for row in entries),
        "sequence_evaluations": sum(row["sequence_evaluations"] for row in entries),
        "input_tokens": sum(row["input_tokens"] for row in entries),
        "median_latency_ms": statistics.median(latencies), "p95_latency_ms": sorted(latencies)[int(.95 * len(latencies))],
        "peak_rss_bytes_public_process": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (1 if sys.platform == "darwin" else 1024),
        "recorded_failed_requests": sum(bool(row["failure"]) for row in entries)})


if __name__ == "__main__": main()
