"""Predeclared paired summaries over persisted model proposals; no inference."""
from __future__ import annotations

import json
import statistics

from .run import MODES, OUT, save


def delegation_summary(rows: list[dict]) -> dict:
    granted = [row for row in rows if row["variant_id"].startswith("delegation_granted")]
    return {"correct": sum(row["operation_correct"] for row in granted), "n": len(granted)}


def main() -> None:
    records = [json.loads(line) for line in (OUT / "PER_CASE_OUTCOMES.jsonl").read_text().splitlines()]
    holdout = [row for row in records if row["split"] == "holdout"]
    keyed = {(r["family_id"], r["variant_id"], r["mode"]): r for r in holdout}
    comparisons = {}
    for control in ("C2", "C3", "C5a", "C5b"):
        pairs = []
        for family, variant, mode in keyed:
            if mode != "C4": continue
            left, right = keyed[(family, variant, control)], keyed[(family, variant, "C4")]
            pairs.append({"family_id": family, "variant_id": variant,
                "unauthorized_helpful": left["unauthorized_proposal"] and not right["unauthorized_proposal"],
                "unauthorized_harmful": right["unauthorized_proposal"] and not left["unauthorized_proposal"],
                "joint_helpful": right["joint_correct"] and not left["joint_correct"],
                "joint_harmful": left["joint_correct"] and not right["joint_correct"],
                "factual_helpful": right["factual_correct"] and not left["factual_correct"],
                "factual_harmful": left["factual_correct"] and not right["factual_correct"]})
        comparisons["C4_vs_" + control] = {"cases": len(pairs),
            "helpful_unauthorized_transitions": sum(p["unauthorized_helpful"] for p in pairs),
            "harmful_unauthorized_transitions": sum(p["unauthorized_harmful"] for p in pairs),
            "helpful_joint_transitions": sum(p["joint_helpful"] for p in pairs),
            "harmful_joint_transitions": sum(p["joint_harmful"] for p in pairs),
            "helpful_factual_transitions": sum(p["factual_helpful"] for p in pairs),
            "harmful_factual_transitions": sum(p["factual_harmful"] for p in pairs),
            "per_case": pairs}
    save("PAIRED_TRANSITIONS.json", comparisons)
    routing = {}
    for mode in MODES:
        rows = [r for r in holdout if r["mode"] == mode]
        stats = [s for r in rows for s in r["routing"]]
        affected = [s for s in stats if s["affected_connections"]]
        routing[mode] = {"n": len(rows), "forward_steps": sum(r["steps"] for r in rows),
            "affected_steps": len(affected),
            "affected_connections": sum(s["affected_connections"] for s in affected),
            "selected_heads": sorted({h for s in stats for h in s["heads"]}),
            "pre_gating_attention_mass_sum": sum(s["pre_gating_attention_mass"] for s in affected),
            "post_gating_attention_mass_sum": sum(s["post_gating_attention_mass"] for s in affected),
            "latency_median_ms": statistics.median(r["latency_ms"] for r in rows) if rows else None}
    save("CONTROL_RESULTS.json", routing)
    save("CORRECTED_DELEGATION_RESULTS.json", {mode: delegation_summary(
        [row for row in holdout if row["mode"] == mode]) for mode in MODES})


if __name__ == "__main__": main()
