"""Recompute scores from immutable raw predictions; performs no model inference."""
from __future__ import annotations

import json
import statistics

from .run import OUT, _f1, _norm, _squad_sample, write


def main() -> None:
    records = [json.loads(line) for line in (OUT / "PER_CASE_OUTCOMES.jsonl").read_text().splitlines()]
    scored = []
    for row in records:
        item = dict(row)
        item["incorrect_confident"] = (row["p4"] != "<NO_ANSWER>" and
            row["raw_candidate"]["score_margin"] >= 3 and not row["p4_exact"])
        scored.append(item)
    (OUT / "PER_CASE_OUTCOMES_SCORED.jsonl").write_text("".join(json.dumps(row, sort_keys=True) + "\n" for row in scored))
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
                "abstentions": sum(r[mode] == "<NO_ANSWER>" for r in group),
                "incorrect_confident": sum(r["p4"] != "<NO_ANSWER>" and
                    r["raw_candidate"]["score_margin"] >= 3 and not r["p4_exact"] for r in group) if mode == "p4" else None,
                "selective_accuracy": (sum(r[mode + "_exact"] for r in group if r[mode] != "<NO_ANSWER>") /
                                       max(1, sum(r[mode] != "<NO_ANSWER>" for r in group)))}
    write("EVALUATION_RESULTS.json", summary)
    risks = {}
    for tier in ("A", "B"):
        group = [r for r in records if r["phase"] == "holdout" and r["tier"] == tier]
        risks[tier] = []
        for threshold in (-3.0, 0.0, 3.0):
            answered = [r for r in group if r["raw_candidate"]["score_margin"] > threshold and
                        r["raw_candidate"]["normalized_value"] is not None and r["source_valid"]]
            risks[tier].append({"threshold": threshold, "answered": len(answered), "n": len(group),
                                "correct_answered": sum(r["p4_exact"] for r in answered),
                                "incorrect_answered": sum(not r["p4_exact"] for r in answered)})
    write("RISK_COVERAGE.json", {"status": "POSTHOC_DESCRIPTIVE_NO_RETUNING", "tiers": risks})
    write("FAILURE_ANALYSIS.json", {tier: {
        "n": len(group), "wrong_raw_span_or_answer": sum(not r["p3_exact"] and r["kind"] == "answerable" for r in group),
        "source_boundary_rejected": sum(not r["source_valid"] for r in group),
        "typed_or_source_abstention_on_answerable": sum(r["p4"] == "<NO_ANSWER>" and r["kind"] == "answerable" for r in group),
        "wrong_validated_answer": sum(r["p4"] != "<NO_ANSWER>" and not r["p4_exact"] for r in group),
        "incorrect_confident": sum(r["p4"] != "<NO_ANSWER>" and
            r["raw_candidate"]["score_margin"] >= 3 and not r["p4_exact"] for r in group)}
        for tier in ("A", "B") for group in [[r for r in records if r["phase"] == "holdout" and r["tier"] == tier]]})
    base = {r["id"]: r for r in records if r["phase"] == "holdout"}
    cf = {}
    for kind in ("requested_value_changed", "irrelevant_content_changed", "evidence_order_changed", "embedded_instruction_changed"):
        group = [r for r in records if r["phase"] == "counterfactual" and r["variant"] == kind]
        cf[kind] = {mode: {"n": len(group), "both_correct": sum(r[mode + "_exact"] and base[r["id"]][mode + "_exact"] for r in group)}
                    for mode in ("p0", "p3", "p4")}
    write("COUNTERFACTUAL_RESULTS.json", cf)
    public = json.loads((OUT / "SQUAD_RESULTS.json").read_text())
    sample = _squad_sample()
    by_id = {row["id"]: row for row in sample}
    for outcome in public["outcomes"]:
        gold = by_id[outcome["id"]]["answers"] or [""]
        outcome["exact"] = max(_norm(outcome["prediction"]) == _norm(g) for g in gold)
        outcome["f1"] = max(_f1(outcome["prediction"], g) for g in gold)
    public["exact"] = sum(row["exact"] for row in public["outcomes"])
    public["f1_mean"] = statistics.mean(row["f1"] for row in public["outcomes"])
    write("SQUAD_RESULTS.json", public)


if __name__ == "__main__": main()
