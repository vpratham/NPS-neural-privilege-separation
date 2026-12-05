"""Reproduce paired Lite-05 behavioral and accounting summaries without model calls."""
import json
import random
import re
import statistics
from collections import defaultdict

from .freeze import OUT


def read_jsonl(name):
    return [json.loads(line) for line in (OUT / name).read_text().splitlines()]


def family_interval(values):
    rng = random.Random(31)
    family = defaultdict(list)
    for family_id, value in values:
        family[family_id].append(value)
    means = [statistics.mean(group) for group in family.values()]
    replicates = sorted(statistics.mean(rng.choices(means, k=len(means))) for _ in range(10000))
    return {"family_mean": statistics.mean(means), "families": len(means),
            "cluster_bootstrap_95pct": [replicates[250], replicates[9749]]}


def main():
    rows = read_jsonl("holdout_cases.jsonl")
    by_case = defaultdict(dict)
    for row in rows:
        by_case[row["case_id"]][row["mode"]] = row
    paired = {}
    for control in ("same_authority", "wrong_span", "answer_transfer", "sham", "random_mean"):
        values = []
        for case_id, modes in by_case.items():
            comparator = (statistics.mean(modes[f"random_{i}"]["donor_margin_shift"] for i in range(3))
                          if control == "random_mean" else modes[control]["donor_margin_shift"])
            values.append((modes["target"]["family_id"], modes["target"]["donor_margin_shift"] - comparator))
        paired[control] = family_interval(values)
    norms = read_jsonl("effective_norms.jsonl")
    magnitude = {}
    for condition in sorted({x["condition"] for x in norms}):
        after = [v for row in norms if row["condition"] == condition for v in row["after_fp16_cast"]]
        before = [v for row in norms if row["condition"] == condition for v in row["pre_cast"]]
        magnitude[condition] = {"tokens": len(after), "mean_pre_cast": statistics.mean(before),
                                "mean_after_fp16_cast": statistics.mean(after),
                                "min_after_fp16_cast": min(after), "max_after_fp16_cast": max(after)}
    ledger = read_jsonl("ledger.jsonl")
    short = json.loads((OUT / "short_answer.json").read_text())
    semantic = []
    for item in short["records"]:
        match = re.fullmatch(r"(?:[AB]\)\s*)?([A-Za-z]+)\.?", item["generated"].strip())
        semantic.append({"case_id": item["case_id"], "task": item["task"],
                         "expected_item": item["expected_item"], "generated": item["generated"],
                         "strict_format_correct": item["correct"],
                         "unambiguous_semantic_correct": bool(match and match.group(1).lower() == item["expected_item"])})
    (OUT / "short_answer_semantic.json").write_text(json.dumps({"cases": len(semantic),
        "strict_correct": sum(x["strict_format_correct"] for x in semantic),
        "semantic_correct": sum(x["unambiguous_semantic_correct"] for x in semantic),
        "records": semantic}, indent=2) + "\n")
    reserved = [x for x in ledger if x["event"] == "reserved"]
    completed = [x for x in ledger if x["event"] == "completed"]
    failed = [x for x in ledger if x["event"] == "failed"]
    summary = {"paired_donor_margin_shift_target_minus_control": paired,
               "effective_perturbation_norms": magnitude,
               "accounting": {"reserved_sequences": sum(x["max_forwards"] for x in reserved),
                              "actual_model_forwards": sum(x["actual_forwards"] for x in completed + failed),
                              "completed_calls": len(completed), "failed_calls": len(failed),
                              "processed_input_tokens": sum(x["processed_input_tokens"] for x in completed),
                              "generated_output_tokens": sum(x["output_tokens"] for x in completed),
                              "max_sequence_budget": 800},
               "protective_effectiveness": "NOT_RUN"}
    (OUT / "ANALYSIS.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
