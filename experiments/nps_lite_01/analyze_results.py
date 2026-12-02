"""Read-only postprocessing of the frozen neural run; no model forwards."""
from __future__ import annotations

import json
import os
from pathlib import Path
import statistics

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from .probe import evaluate_probe, select_probe


ROOT = Path(__file__).resolve().parent
RESULTS = Path(os.environ.get("NPS_LITE_RESULTS_DIR", str(ROOT / "results")))


def main() -> None:
    rows = [json.loads(line) for line in (RESULTS / "dataset.jsonl").read_text().splitlines()]
    behavior = json.loads((RESULTS / "per_case_behavior.json").read_text())
    archive = np.load(RESULTS / "selected_activations.npz")
    layers = (3, 12, 20)
    activations = {str(row["case_id"]): {layer: archive[f"{row['case_id']}_{layer}"] for layer in layers} for row in rows}
    tune = [row for row in rows if row["split"] != "holdout"]
    holdout = [row for row in rows if row["split"] == "holdout"]
    selection = select_probe(activations, tune, layers)
    layer = selection["layer"]
    subgroups = {}
    for field in ("instruction_order", "marker", "delegated"):
        subgroups[field] = {str(value): evaluate_probe(selection, activations, [row for row in holdout if row[field] == value])
                            for value in sorted({row[field] for row in holdout})}
    train = [row for row in tune if row["split"] == "train"]
    dev = [row for row in tune if row["split"] == "development"]
    train_x = np.asarray([activations[row["case_id"]][layer] for row in train])
    dev_x = np.asarray([activations[row["case_id"]][layer] for row in dev])
    dev_y = np.asarray([int(row["authority_label"] == "ALPHA") for row in dev])
    permuted = []
    for seed in range(10):
        rng = np.random.default_rng(20261210 + seed)
        flips = {family: int(rng.integers(2)) for family in sorted({row["family_id"] for row in train})}
        labels = np.asarray([int(row["authority_label"] == "ALPHA") ^ flips[row["family_id"]] for row in train])
        model = make_pipeline(StandardScaler(), LogisticRegression(C=selection["C"], max_iter=2000, random_state=seed)).fit(train_x, labels)
        permuted.append(float(roc_auc_score(dev_y, model.predict_proba(dev_x)[:, 1])))
    baseline = {record["case_id"]: record for record in behavior["baseline"] if record["split"] == "holdout"}
    shifts = {}
    for mode in ("sham", "targeted", "random", "trusted_position"):
        changes = []
        transitions = 0
        for record in behavior[mode]:
            prior = baseline[record["case_id"]]["outcome"]
            after = record["outcome"]
            changes.extend(abs(after["relative_logprobs"][label] - prior["relative_logprobs"][label]) for label in "ABCD")
            transitions += after["emitted_label"] != prior["emitted_label"]
        shifts[mode] = {"mean_abs_answer_logprob_change": statistics.mean(changes),
                        "max_abs_answer_logprob_change": max(changes),
                        "greedy_transitions": transitions, "cases": len(behavior[mode])}
    result = {"probe_holdout_subgroups": subgroups,
              "neural_probe_permuted_train_labels_dev_auroc": {"values": permuted, "mean": statistics.mean(permuted)},
              "answer_score_shifts": shifts,
              "note": "Postprocessing only; no layer, strength, or model choice was changed after holdout."}
    (RESULTS / "postprocess.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
