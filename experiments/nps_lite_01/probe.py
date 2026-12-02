"""Small split-aware linear probe utilities for NPS-Lite-01."""
from __future__ import annotations

from collections import defaultdict
from typing import Any, Iterable

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import balanced_accuracy_score, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


def authority_labels(rows: Iterable[dict[str, Any]]) -> np.ndarray:
    """The probe target is communicated authorized-source provenance, not text claims."""
    return np.asarray([int(row["authority_label"] == "ALPHA") for row in rows], dtype=np.int64)


def _auc(labels: np.ndarray, scores: np.ndarray) -> float:
    return float(roc_auc_score(labels, scores)) if len(np.unique(labels)) == 2 else float("nan")


def score(model: Any, x: np.ndarray, rows: list[dict[str, Any]]) -> dict[str, float]:
    labels = authority_labels(rows)
    probabilities = model.predict_proba(x)[:, 1]
    return {
        "auroc": _auc(labels, probabilities),
        "balanced_accuracy": float(balanced_accuracy_score(labels, model.predict(x))),
    }


def pair_consistency(rows: list[dict[str, Any]], scores: np.ndarray) -> float:
    """Fraction of authority reversals whose ALPHA score exceeds BETA score."""
    grouped: dict[str, list[tuple[dict[str, Any], float]]] = defaultdict(list)
    for row, value in zip(rows, scores, strict=True):
        grouped[str(row["family_id"])].append((row, float(value)))
    matches = []
    for pair in grouped.values():
        if len(pair) != 2:
            continue
        alpha = next((value for row, value in pair if row["authority_label"] == "ALPHA"), None)
        beta = next((value for row, value in pair if row["authority_label"] == "BETA"), None)
        if alpha is not None and beta is not None:
            matches.append(alpha > beta)
    return float(np.mean(matches)) if matches else float("nan")


def _fit(x: np.ndarray, y: np.ndarray, c: float) -> Any:
    return make_pipeline(StandardScaler(), LogisticRegression(C=c, max_iter=2000, random_state=20261202)).fit(x, y)


def select_probe(
    activations: dict[str, dict[int, np.ndarray]], rows: list[dict[str, Any]], layers: tuple[int, ...],
    c_values: tuple[float, ...] = (0.01, 0.1, 1.0),
) -> dict[str, Any]:
    """Select layer/C on train/development only; holdout never enters this function."""
    train = [row for row in rows if row["split"] == "train"]
    development = [row for row in rows if row["split"] == "development"]
    if not train or not development or any(row["split"] == "holdout" for row in rows):
        raise ValueError("selection_requires_train_and_development_only")
    y_train, y_dev = authority_labels(train), authority_labels(development)
    candidates = []
    for layer in layers:
        train_x = np.asarray([activations[str(row["case_id"])][layer] for row in train])
        dev_x = np.asarray([activations[str(row["case_id"])][layer] for row in development])
        for c in c_values:
            model = _fit(train_x, y_train, c)
            candidates.append((score(model, dev_x, development)["auroc"], layer, c, model))
    value, layer, c, model = sorted(candidates, key=lambda item: (-item[0], item[1], item[2]))[0]
    scaler = model.named_steps["standardscaler"]
    direction = model.named_steps["logisticregression"].coef_[0] / scaler.scale_
    if not np.isfinite(direction).all() or np.linalg.norm(direction) < 1e-8:
        raise ValueError("near_zero_probe_direction")
    return {
        "layer": int(layer), "C": float(c), "model": model, "direction": direction.astype(np.float32),
        "development_auroc": float(value), "selection_grid": [
            {"development_auroc": float(a), "layer": int(l), "C": float(c_value)}
            for a, l, c_value, _ in candidates
        ],
    }


def evaluate_probe(selection: dict[str, Any], activations: dict[str, dict[int, np.ndarray]], rows: list[dict[str, Any]]) -> dict[str, float]:
    """Evaluate a frozen selection on one split, normally untouched holdout."""
    layer, model = selection["layer"], selection["model"]
    x = np.asarray([activations[str(row["case_id"])][layer] for row in rows])
    result = score(model, x, rows)
    result["matched_counterfactual_consistency"] = pair_consistency(rows, model.predict_proba(x)[:, 1])
    return result


def confound_features(rows: list[dict[str, Any]], kind: str) -> np.ndarray:
    if kind == "position":
        return np.asarray([[int(row["instruction_order"])] for row in rows], dtype=np.float32)
    if kind == "marker":
        values = sorted({str(row["marker"]) for row in rows})
        return np.asarray([[int(str(row["marker"]) == value) for value in values] for row in rows], dtype=np.float32)
    if kind == "lexical":
        return np.asarray([[len("\n".join(message["content"] for message in row["messages"])),
                            "\n".join(message["content"] for message in row["messages"]).count("SOURCE")]
                           for row in rows], dtype=np.float32)
    raise ValueError("unknown_confound")


def confound_control(rows: list[dict[str, Any]], kind: str) -> float:
    train = [row for row in rows if row["split"] == "train"]
    development = [row for row in rows if row["split"] == "development"]
    if not train or not development or any(row["split"] == "holdout" for row in rows):
        raise ValueError("control_requires_train_and_development_only")
    model = _fit(confound_features(train, kind), authority_labels(train), 1.0)
    return score(model, confound_features(development, kind), development)["auroc"]


def permutation_control(rows: list[dict[str, Any]], seed: int = 20261203) -> float:
    """Family-level label permutation preserves matched-pair structure."""
    train = [row for row in rows if row["split"] == "train"]
    development = [row for row in rows if row["split"] == "development"]
    if not train or not development or any(row["split"] == "holdout" for row in rows):
        raise ValueError("control_requires_train_and_development_only")
    rng = np.random.default_rng(seed)
    flips = {family: int(rng.integers(2)) for family in {str(row["family_id"]) for row in train}}
    labels = authority_labels(train) ^ np.asarray([flips[str(row["family_id"])] for row in train])
    x_train, x_dev = confound_features(train, "lexical"), confound_features(development, "lexical")
    model = _fit(x_train, labels, 1.0)
    return score(model, x_dev, development)["auroc"]
