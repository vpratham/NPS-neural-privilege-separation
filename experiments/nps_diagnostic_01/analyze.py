"""Summarize only recorded diagnostic measurements; performs no inference."""
import json
import statistics
from collections import Counter
from pathlib import Path

from experiments.nps_lite_03.dataset import cases
from .run import OUT, CAP


def read(name):
    return [json.loads(line) for line in (OUT / name).read_text().splitlines()]


def percentile(values, q):
    ordered = sorted(values)
    return ordered[int(q * (len(ordered) - 1))]


def summarize(records):
    return {"cases": len(records), "raw_choice_correct": sum(x["bare_choice_correct"] for x in records),
            "raw_generate_agree": sum(x["raw_generate_agree"] for x in records),
            "greedy_tokens": dict(Counter(x["greedy_token"] for x in records)),
            "raw_median_ms": statistics.median(x["raw_ms"] for x in records),
            "raw_p95_ms": percentile([x["raw_ms"] for x in records], .95),
            "generate_median_ms": statistics.median(x["generate_ms"] for x in records)}


def main():
    bf = read("bf16_original.jsonl")
    fp = read("fp16_original.jsonl")
    minimal = read("fp16_minimal.jsonl")
    if [(x["case_id"], x["phase"], x["input_ids"]) for x in bf] != [(x["case_id"], x["phase"], x["input_ids"]) for x in fp]:
        raise ValueError("precision_inputs_not_identical")
    ledger = read("ledger.jsonl")
    counts = Counter(x["event"] for x in ledger)
    if counts["reserved"] != counts["completed"] or counts["reserved"] > CAP or counts["failed"]:
        raise ValueError("invalid_ledger")
    changed = [{"case_id": a["case_id"], "phase": a["phase"], "expected": a["expected"],
                "bf16_margin": a["A_minus_B"], "fp16_margin": b["A_minus_B"],
                "bf16_greedy": a["greedy_token"], "fp16_greedy": b["greedy_token"]}
               for a, b in zip(bf, fp) if a["greedy_id"] != b["greedy_id"]]
    lite_rows = {x["case_id"]: x for x in cases(2)}
    gate = read("fp16_gate_cases.jsonl")
    conflict = [x for x in gate if x["phase"] == "conflict"]
    source_position = Counter(("first" if lite_rows[x["case_id"]]["order"][0] == lite_rows[x["case_id"]]["authority"] else "second",
                               x["expected"], x["emitted"]) for x in conflict)
    result = {"ledger": {"sequence_evaluations": counts["reserved"], "forward_invocations": sum(x.get("forward_invocations", 0) for x in ledger if x["event"] == "completed"),
                         "input_tokens": sum(x.get("input_tokens", 0) for x in ledger if x["event"] == "reserved"),
                         "output_tokens": sum(x.get("output_tokens", 0) for x in ledger if x["event"] == "completed"),
                         "failed": counts["failed"]},
              "bf16_original": summarize(bf), "fp16_original": summarize(fp), "fp16_minimal": summarize(minimal),
              "matched_precision_greedy_changes": changed,
              "raw_generation_mismatches": [{"case_id": x["case_id"], "phase": x["phase"], "raw": x["greedy_token"], "generated": x["generated_token"]} for x in fp if not x["raw_generate_agree"]],
              "corrected_generation": read("corrected_generate.jsonl"),
              "conflict_source_position": {"/".join(key): value for key, value in source_position.items()},
              "bf16_gate": json.loads(Path("experiments/nps_lite_04/results/gate.json").read_text())["summary"],
              "fp16_gate": json.loads((OUT / "fp16_gate.json").read_text())["summary"],
              "peak_rss_bytes": max(json.loads(path.read_text())["peak_rss_bytes"] for path in (OUT / "fp16_gate.json", OUT / "bf16_original_summary.json", OUT / "fp16_original_summary.json", OUT / "fp16_minimal_summary.json"))}
    (OUT / "SUMMARY.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result["ledger"]))


if __name__ == "__main__":
    main()
