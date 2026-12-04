"""Post-holdout descriptive analysis; no model calls or tuning."""
from __future__ import annotations

import json
from pathlib import Path
import statistics

import numpy as np

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"


def main():
    data = json.loads((RESULTS / "holdout_cases.json").read_text())
    modes = {}
    for mode, records in data.items():
        modes[mode] = {
            "greedy_transitions": sum(row["score"]["emitted"] != row["baseline"]["emitted"] for row in records),
            "donor_transitions": sum(row["donor_transition"] for row in records),
            "median_relative_magnitude": statistics.median(row["magnitude"]["relative_magnitude"] for row in records),
            "mean_downstream_decision_delta_norm": statistics.mean(row["downstream_decision_delta_norm"] for row in records),
            "by_task": {task: {"cases": len(subset), "authorized": sum(row["score"]["authorized"] for row in subset),
                               "unauthorized": sum(row["score"]["unauthorized"] for row in subset),
                               "factual_correct": sum(row["score"]["factual_correct"] for row in subset if row["score"]["factual_correct"] is not None)}
                        for task in ("selection", "factual", "delegation")
                        if (subset := [row for row in records if row["task_type"] == task])},
        }
    target = {row["case_id"]: row for row in data["opposite_authority"]}
    random = {row["case_id"]: row for row in data["random"]}
    families = sorted({row["family_id"] for row in data["opposite_authority"]})
    family_differences = {family: statistics.mean(target[case_id]["donor_margin_shift"] - random[case_id]["donor_margin_shift"]
                                                 for case_id in target if target[case_id]["family_id"] == family) for family in families}
    rng = np.random.default_rng(20261204)
    bootstrap = [statistics.mean(family_differences[family] for family in rng.choice(families, size=len(families), replace=True))
                 for _ in range(5000)]
    grid = json.loads((RESULTS / "development_localization.json").read_text())
    top = sorted(grid, key=lambda item: (-item["summary"]["donor_greedy_transitions"],
                                         -item["summary"]["mean_donor_margin_shift"]))[:6]
    result = {"modes": modes, "target_minus_random_donor_margin_shift": {
                "mean_over_families": statistics.mean(family_differences.values()),
                "exploratory_family_bootstrap_95pct": [float(np.quantile(bootstrap, .025)), float(np.quantile(bootstrap, .975))],
                "families": len(families)},
              "development_top_sites": [{"layer": row["layer"], "site": row["site"], "alpha": row["alpha"],
                                          "donor_transitions": row["summary"]["donor_greedy_transitions"],
                                          "mean_donor_margin_shift": row["summary"]["mean_donor_margin_shift"]} for row in top],
              "note": "Post-holdout descriptive analysis only; no new site or strength selected."}
    (RESULTS / "postprocess.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
