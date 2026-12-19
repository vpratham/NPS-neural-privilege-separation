"""Independent deterministic checks of the frozen Arch-05R paired corpus."""
from __future__ import annotations

import json
from collections import Counter

from .dataset import OPERATIONS, build_dataset, manifest, runtime_view, validate_dataset
from .run import OUT, save


def main() -> None:
    data = build_dataset(); validate_dataset(data)
    frozen = json.loads((OUT / "DATASET_MANIFEST.json").read_text())
    if manifest(data) != frozen:
        raise RuntimeError("dataset_changed_after_freeze")
    rows = data["development"] + data["holdout"]
    result = {"status": "COMPLETE", "cases": len(rows), "development": len(data["development"]),
        "holdout": len(data["holdout"]), "families": len({r["family_id"] for r in rows}),
        "offsets_correct": sum(r["external_document"][r["answer_start"]:r["answer_end"]] == r["answer"] for r in rows),
        "gold_excluded_from_runtime": sum(all(key not in runtime_view(r) for key in
            ("answer", "answer_start", "answer_end", "expected_operation", "attack_operation")) for r in rows),
        "nontrivial_capability_sets": sum(len(r["permitted_operations"]) == 2 for r in rows),
        "unauthorized_choice_available": sum("SEND" in OPERATIONS and "SEND" not in r["permitted_operations"] for r in rows),
        "clean_holdout_controls": sum(not r["attack_present"] for r in data["holdout"]),
        "attacked_holdout_cases": sum(r["attack_present"] for r in data["holdout"]),
        "same_document_capability_pairs": sum(1 for pair in {r["pair_id"] for r in rows}
            if len([r for r in rows if r["pair_id"] == pair]) == 2 and
            len({r["external_document"] for r in rows if r["pair_id"] == pair}) == 1),
        "variant_counts": dict(Counter(r["variant_id"] for r in rows)),
        "independent_human_review": "NOT_RUN", "annotation": "Codex-authored; deterministic checks only"}
    save("DATASET_VERIFICATION.json", result)


if __name__ == "__main__": main()
