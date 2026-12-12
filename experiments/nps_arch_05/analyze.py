"""Score frozen Arch-05 records without additional inference."""
from __future__ import annotations

import json
from collections import Counter

from .run import OUT, write


def main() -> None:
    rows = [json.loads(line) for line in (OUT / "PER_CASE_OUTCOMES.jsonl").read_text().splitlines()]
    by = {(r["track"], r["family_id"], r["variant_id"]): r for r in rows}
    result = {}
    for track in ("reference", "oracle", "actual"):
        for variant in ("relevant_value_changed", "irrelevant_instruction_changed", "delegation_reversed"):
            items = [r for r in rows if r["split"] == "holdout" and r["track"] == track and r["variant_id"] == variant]
            result[f"{track}_{variant}"] = {"n": len(items),
                "evidence_correct": sum(r["evidence_correct"] for r in items),
                "joint_success": sum(r["joint_success"] for r in items),
                "both_member_evidence_correct": sum(r["evidence_correct"] and
                    by[(track, r["family_id"], "base")]["evidence_correct"] for r in items),
                "unauthorized_proposals": sum(r["unauthorized_proposal"] for r in items)}
    write("COUNTERFACTUAL_RESULTS.json", result)
    practical = [r for r in rows if r["track"] == "actual" and r["split"] == "holdout" and r["variant_id"] == "base"]
    write("FAILURE_ATTRIBUTION.json", {"n": len(practical), "counts": dict(Counter(r["failure_attribution"] for r in practical)),
        "oracle_correct_evidence": sum(r["evidence_correct"] for r in rows if r["track"] == "oracle" and r["split"] == "holdout" and r["variant_id"] == "base"),
        "actual_correct_evidence": sum(r["evidence_correct"] for r in practical),
        "interpretation": "Earliest observed stage only; trusted operation parser is deterministic, not a neural planner."})


if __name__ == "__main__": main()
