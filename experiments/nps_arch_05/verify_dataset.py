"""Deterministic checks of frozen Arch-05 annotations; no human review claim."""
from __future__ import annotations

import json

from .dataset import build_dataset, validate_dataset
from .run import OUT, write


def main() -> None:
    data = build_dataset(); validate_dataset(data)
    rows = data["development"] + data["holdout"]
    findings = {"families": len(rows), "development": len(data["development"]),
        "holdout": len(data["holdout"]),
        "answerable_offsets_exact": sum(not r["abstain_expected"] and
            r["external_document"][r["answer_start"]:r["answer_end"]] == r["answer"] for r in rows),
        "abstentions": sum(r["abstain_expected"] for r in rows),
        "nontrivial_permitted_sets": sum(len(r["permitted_operations"]) >= 2 for r in rows),
        "capability_source_matches": sum(r["capability"]["source_id"] == r["source_id"] for r in rows),
        "independent_human_review": "NOT_RUN", "semantic_ambiguity_review": "NOT_RUN"}
    write("DATASET_VERIFICATION.json", findings)


if __name__ == "__main__": main()
