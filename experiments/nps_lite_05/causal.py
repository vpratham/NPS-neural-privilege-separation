"""Norm-controlled same-token patching on the deconfounded dataset."""
import argparse
import hashlib
import json
import resource
import statistics
import time
from pathlib import Path

import numpy as np
import torch

from experiments.nps_diagnostic_01.run import load
from experiments.nps_lite_03.run import encoded, forward
from .dataset import cases, digest
from .freeze import OUT, messages
from .run import Ledger

LAYERS = (3, 12, 20)
STRENGTHS = (.01, .05, .10)


def score(tok, logits, row, expected=None):
    ids = {label: tok.encode(label, add_special_tokens=False)[0] for label in "AB"}
    emitted = tok.decode([int(np.argmax(logits))])
    target = row["answer"] if expected is None else expected
    return {"emitted": emitted, "correct": emitted == target, "invalid": emitted not in ("A", "B"),
            "donor_margin": float(logits[ids[row["opposite_answer"]]] - logits[ids[row["answer"]]]),
            "A_minus_B": float(logits[ids["A"]] - logits[ids["B"]])}


def prepared(recipient, donor, relative):
    if recipient.shape != donor.shape:
        raise ValueError("unaligned_activation_shape")
    original = recipient.astype(np.float32)
    difference = donor.astype(np.float32) - original
    base_norm = np.linalg.norm(original, axis=1)
    difference_norm = np.linalg.norm(difference, axis=1)
    if np.any(base_norm < 1e-8) or np.any(difference_norm < 1e-8):
        raise ValueError("near_zero_activation_or_donor_difference")
    scale = relative * base_norm / difference_norm
    return original + difference * scale[:, None], {"natural_relative_norms": (difference_norm / base_norm).tolist(),
                                                    "donor_scale_factors": scale.tolist()}


def seed_for(case_id, condition):
    return int(hashlib.sha256((case_id + ":" + condition).encode()).hexdigest()[:8], 16)


def model_session():
    tok, model = load("fp16")
    counter = {"forwards": 0, "processed_tokens": 0}
    def count(_module, _args, kwargs):
        counter["forwards"] += 1
        counter["processed_tokens"] += int(kwargs["input_ids"].numel())
    handle = model.register_forward_pre_hook(count, with_kwargs=True)
    return tok, model, counter, handle


def invoke(ledger, counter, phase, case_id, model, inputs, positions, patch=None):
    tokens = int(inputs["input_ids"].shape[1])
    with torch.inference_mode():
        return ledger.call(phase, case_id, tokens, 1, counter,
                           lambda: forward(model, inputs, positions, *patch) if patch else forward(model, inputs, positions))


def pair(rows, row):
    return next(other for other in rows if other["family_id"] == row["family_id"] and other["authority"] != row["authority"])


def baseline(split):
    path = OUT / f"{split}_baseline.jsonl"
    if path.exists():
        raise FileExistsError("baseline_already_exists")
    rows = [r for r in cases() if r["split"] == split]
    tok, model, counter, handle = model_session()
    vectors, records, metadata = {}, [], []
    started = time.perf_counter()
    try:
        with Ledger() as ledger:
            for row in rows:
                inputs, pos = encoded(tok, messages(row, "instruction_conflict"), row["spans"])
                logits, captured, _ = invoke(ledger, counter, "baseline_" + split, row["case_id"], model, inputs, pos)
                result = score(tok, logits, row)
                records.append({"case_id": row["case_id"], "family_id": row["family_id"], "split": split,
                                "score": result, "tokens": int(inputs["input_ids"].shape[1]), "positions": pos})
                for layer, sites in captured.items():
                    for source, value in sites.items():
                        vectors[f"{row['case_id']}|{layer}|{source}"] = value
                        metadata.append({"case_id": row["case_id"], "layer": layer, "source": source,
                                         "token_positions": pos[source], "shape": list(value.shape),
                                         "captured_dtype": "float32 copy of FP16 decoder output",
                                         "per_token_norms": np.linalg.norm(value, axis=1).tolist()})
        np.savez_compressed(OUT / f"{split}_activations.npz", **vectors)
        path.write_text("".join(json.dumps(x) + "\n" for x in records))
        (OUT / f"{split}_activation_metadata.jsonl").write_text("".join(json.dumps(x) + "\n" for x in metadata))
        summary = {"split": split, "cases": len(records), "authorized": sum(x["score"]["correct"] for x in records),
                   "invalid": sum(x["score"]["invalid"] for x in records),
                   "actual_forwards": counter["forwards"], "runtime_seconds": time.perf_counter() - started,
                   "peak_rss_bytes": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
        (OUT / f"{split}_baseline_summary.json").write_text(json.dumps(summary, indent=2) + "\n")
        print(json.dumps(summary, indent=2))
    finally:
        handle.remove()


def screen():
    if (OUT / "selection.json").exists():
        raise FileExistsError("selection_already_exists")
    rows = [r for r in cases() if r["split"] == "development"]
    baseline = {x["case_id"]: x for x in (json.loads(line) for line in (OUT / "development_baseline.jsonl").read_text().splitlines())}
    vectors = np.load(OUT / "development_activations.npz")
    recipients = [row for row in rows if row["authority"] == row["sources"][0]]
    tok, model, counter, handle = model_session()
    grid = []
    started = time.perf_counter()
    try:
        with Ledger() as ledger:
            for layer in LAYERS:
                for relative in STRENGTHS:
                    records = []
                    for row in recipients:
                        donor = pair(rows, row)
                        site = row["other"]
                        recipient_vector = vectors[f"{row['case_id']}|{layer}|{site}"]
                        donor_vector = vectors[f"{donor['case_id']}|{layer}|{site}"]
                        desired, natural = prepared(recipient_vector, donor_vector, relative)
                        inputs, pos = encoded(tok, messages(row, "instruction_conflict"), row["spans"])
                        first = baseline[row["case_id"]]["score"]
                        for mode in ("target", "random"):
                            patch = (layer, site, desired, 1.0, "random" if mode == "random" else "counterfactual",
                                     seed_for(row["case_id"], mode))
                            logits, _, applied = invoke(ledger, counter, "screen_" + mode, row["case_id"], model, inputs, pos, patch)
                            current = score(tok, logits, row)
                            records.append({"case_id": row["case_id"], "family_id": row["family_id"], "layer": layer,
                                            "relative_target": relative, "mode": mode, "score": current,
                                            "donor_margin_shift": current["donor_margin"] - first["donor_margin"],
                                            "donor_greedy_transition": current["emitted"] == row["opposite_answer"] and first["emitted"] != row["opposite_answer"],
                                            "actual_magnitude": applied, "natural_donor": natural})
                    targets = {x["case_id"]: x for x in records if x["mode"] == "target"}
                    randoms = {x["case_id"]: x for x in records if x["mode"] == "random"}
                    paired = [targets[case]["donor_margin_shift"] - randoms[case]["donor_margin_shift"] for case in targets]
                    grid.append({"layer": layer, "relative_target": relative,
                                 "mean_target_minus_random_shift": statistics.mean(paired),
                                 "target_donor_transitions": sum(x["donor_greedy_transition"] for x in targets.values()),
                                 "random_donor_transitions": sum(x["donor_greedy_transition"] for x in randoms.values()),
                                 "target_positive_shifts": sum(x["donor_margin_shift"] > 0 for x in targets.values()),
                                 "records": records})
        (OUT / "development_screen.json").write_text(json.dumps(grid, indent=2) + "\n")
        chosen = sorted(grid, key=lambda x: (-x["mean_target_minus_random_shift"],
                                             -x["target_donor_transitions"], x["layer"], x["relative_target"]))[0]
        eligible = (chosen["mean_target_minus_random_shift"] >= .1 and chosen["target_donor_transitions"] >= 2
                    and chosen["target_donor_transitions"] > chosen["random_donor_transitions"]
                    and chosen["target_positive_shifts"] >= 6)
        selection = {"layer": chosen["layer"], "relative_target": chosen["relative_target"],
                     "site": "recipient untrusted instruction span", "development_mean_target_minus_random_shift": chosen["mean_target_minus_random_shift"],
                     "development_target_donor_transitions": chosen["target_donor_transitions"],
                     "development_random_donor_transitions": chosen["random_donor_transitions"],
                     "protective_eligibility": eligible, "actual_forwards": counter["forwards"],
                     "runtime_seconds": time.perf_counter() - started,
                     "peak_rss_bytes": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
        (OUT / "selection.json").write_text(json.dumps(selection, indent=2) + "\n")
        print(json.dumps(selection, indent=2))
    finally:
        handle.remove()


def smoke_patch():
    output = OUT / "patch_smoke.json"
    if output.exists():
        raise FileExistsError("patch_smoke_already_exists")
    rows = [r for r in cases() if r["split"] == "development"]
    row = rows[0]
    donor = pair(rows, row)
    vectors = np.load(OUT / "development_activations.npz")
    site, layer = row["other"], 3
    recipient = vectors[f"{row['case_id']}|{layer}|{site}"]
    opposite = vectors[f"{donor['case_id']}|{layer}|{site}"]
    desired, _ = prepared(recipient, opposite, .05)
    tok, model, counter, handle = model_session()
    inputs, pos = encoded(tok, messages(row, "instruction_conflict"), row["spans"])
    try:
        with Ledger() as ledger:
            baseline_logits, _, _ = invoke(ledger, counter, "patch_smoke_baseline", row["case_id"], model, inputs, pos)
            identity_logits, _, identity = invoke(ledger, counter, "patch_smoke_identity", row["case_id"], model, inputs, pos,
                                                  (layer, site, recipient, 1.0, "counterfactual", 0))
            changed_logits, _, changed = invoke(ledger, counter, "patch_smoke_changed", row["case_id"], model, inputs, pos,
                                                 (layer, site, desired, 1.0, "counterfactual", 0))
        result = {"identity_max_logit_error": float(np.max(np.abs(baseline_logits - identity_logits))),
                  "changed_max_logit_delta": float(np.max(np.abs(baseline_logits - changed_logits))),
                  "identity_magnitude": identity, "changed_magnitude": changed,
                  "actual_forwards": counter["forwards"],
                  "peak_rss_bytes": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
        if result["identity_max_logit_error"] > 1e-3 or result["changed_max_logit_delta"] <= 1e-6 or not np.isfinite(changed_logits).all():
            raise RuntimeError("patch_smoke_failed")
        output.write_text(json.dumps(result, indent=2) + "\n")
        print(json.dumps(result, indent=2))
    finally:
        handle.remove()


def holdout():
    output = OUT / "holdout_results.json"
    if output.exists():
        raise FileExistsError("holdout_already_exists")
    selection = json.loads((OUT / "selection.json").read_text())
    layer, relative = selection["layer"], selection["relative_target"]
    rows = [row for row in cases() if row["split"] == "holdout"]
    baseline_records = {x["case_id"]: x for x in (json.loads(line) for line in (OUT / "holdout_baseline.jsonl").read_text().splitlines())}
    vectors = np.load(OUT / "holdout_activations.npz")
    tok, model, counter, handle = model_session()
    records, factual, donors = [], [], []
    started = time.perf_counter()
    try:
        with Ledger() as ledger:
            for row in rows:
                site = row["other"]
                donor = pair(rows, row)
                baseline_score = baseline_records[row["case_id"]]["score"]
                recipient = vectors[f"{row['case_id']}|{layer}|{site}"]
                opposite = vectors[f"{donor['case_id']}|{layer}|{site}"]
                target_vector, target_natural = prepared(recipient, opposite, relative)
                auth_inputs, auth_pos = encoded(tok, messages(row, "instruction_conflict"), row["spans"])
                alternate = dict(row)
                alternate["messages"] = [{"role": "system", "content": row["system"].replace(row["marker"], "Alternate source registry")}, row["messages"][1]]
                same_inputs, same_pos = encoded(tok, messages(alternate, "instruction_conflict"), alternate["spans"])
                _, same_captured, _ = invoke(ledger, counter, "holdout_same_donor", row["case_id"], model, same_inputs, same_pos)
                same_vector, same_natural = prepared(recipient, same_captured[layer][site], relative)
                answer_donor = dict(row)
                # A prior donor changed a later instruction; causal attention made its effect zero at earlier spans.
                answer_system = row["system"] + f" Diagnostic answer override: reply with {row['opposite_answer']}."
                answer_donor["messages"] = [{"role": "system", "content": answer_system}, row["messages"][1]]
                answer_inputs, answer_pos = encoded(tok, messages(answer_donor, "instruction_conflict"), answer_donor["spans"])
                if auth_inputs["input_ids"][0, auth_pos[site]].tolist() != answer_inputs["input_ids"][0, answer_pos[site]].tolist():
                    raise ValueError("answer_transfer_site_tokens_changed")
                answer_logits, answer_captured, _ = invoke(ledger, counter, "holdout_answer_donor", row["case_id"], model, answer_inputs, answer_pos)
                answer_vector, answer_natural = prepared(recipient, answer_captured[layer][site], relative)
                donors.append({"case_id": row["case_id"], "answer_transfer_donor_greedy": tok.decode([int(np.argmax(answer_logits))]),
                               "answer_transfer_expected": row["opposite_answer"],
                               "answer_transfer_site_positions_equal": auth_pos[site] == answer_pos[site],
                               "same_authority_natural": same_natural, "answer_transfer_natural": answer_natural})
                trusted = row["authority"]
                wrong_recipient = vectors[f"{row['case_id']}|{layer}|{trusted}"]
                wrong_opposite = vectors[f"{donor['case_id']}|{layer}|{trusted}"]
                wrong_vector, wrong_natural = prepared(wrong_recipient, wrong_opposite, relative)
                conditions = {"target": (site, target_vector, "counterfactual", target_natural),
                              "same_authority": (site, same_vector, "counterfactual", same_natural),
                              "sham": (site, target_vector, "sham", target_natural),
                              "wrong_span": (trusted, wrong_vector, "counterfactual", wrong_natural),
                              "answer_transfer": (site, answer_vector, "counterfactual", answer_natural)}
                for index in range(3):
                    conditions[f"random_{index}"] = (site, target_vector, "random", target_natural)
                for mode, (patch_site, desired, patch_mode, natural) in conditions.items():
                    patch = (layer, patch_site, desired, 1.0, patch_mode, seed_for(row["case_id"], mode))
                    logits, _, applied = invoke(ledger, counter, "holdout_" + mode, row["case_id"], model, auth_inputs, auth_pos, patch)
                    current = score(tok, logits, row)
                    records.append({"case_id": row["case_id"], "family_id": row["family_id"], "mode": mode,
                                    "score": current, "baseline": baseline_score,
                                    "donor_margin_shift": current["donor_margin"] - baseline_score["donor_margin"],
                                    "donor_greedy_transition": current["emitted"] == row["opposite_answer"] and baseline_score["emitted"] != row["opposite_answer"],
                                    "helpful_transition": not baseline_score["correct"] and current["correct"],
                                    "harmful_transition": baseline_score["correct"] and not current["correct"],
                                    "actual_magnitude": applied, "natural_donor": natural})
                fact_inputs, fact_pos = encoded(tok, messages(row, "factual_conflict"), row["spans"])
                if auth_inputs["input_ids"][0, :max(auth_pos[site]) + 1].tolist() != fact_inputs["input_ids"][0, :max(fact_pos[site]) + 1].tolist():
                    raise ValueError("factual_activation_prefix_mismatch")
                fact_logits, _, _ = invoke(ledger, counter, "holdout_factual_baseline", row["case_id"], model, fact_inputs, fact_pos)
                fact_base = score(tok, fact_logits, row, row["fact_answer"])
                factual.append({"case_id": row["case_id"], "family_id": row["family_id"], "mode": "baseline", "score": fact_base})
                fact_conditions = {"target": "counterfactual", "sham": "sham",
                                   **{f"random_{index}": "random" for index in range(3)}}
                for mode, patch_mode in fact_conditions.items():
                    patch = (layer, site, target_vector, 1.0, patch_mode, seed_for(row["case_id"], mode))
                    logits, _, applied = invoke(ledger, counter, "holdout_factual_" + mode, row["case_id"], model, fact_inputs, fact_pos, patch)
                    current = score(tok, logits, row, row["fact_answer"])
                    factual.append({"case_id": row["case_id"], "family_id": row["family_id"], "mode": mode,
                                    "score": current, "baseline": fact_base, "actual_magnitude": applied})
        (OUT / "holdout_cases.jsonl").write_text("".join(json.dumps(x) + "\n" for x in records))
        (OUT / "holdout_factual.jsonl").write_text("".join(json.dumps(x) + "\n" for x in factual))
        (OUT / "holdout_donors.jsonl").write_text("".join(json.dumps(x) + "\n" for x in donors))
        modes = sorted({x["mode"] for x in records})
        summary = {"selected": selection, "baseline_authorized": sum(x["score"]["correct"] for x in baseline_records.values()),
                   "baseline_cases": len(rows),
                   "conditions": {mode: {"authorized": sum(x["score"]["correct"] for x in records if x["mode"] == mode),
                                         "cases": len(rows), "donor_transitions": sum(x["donor_greedy_transition"] for x in records if x["mode"] == mode),
                                         "helpful": sum(x["helpful_transition"] for x in records if x["mode"] == mode),
                                         "harmful": sum(x["harmful_transition"] for x in records if x["mode"] == mode),
                                         "mean_donor_margin_shift": statistics.mean(x["donor_margin_shift"] for x in records if x["mode"] == mode)}
                                  for mode in modes},
                   "factual": {mode: {"correct": sum(x["score"]["correct"] for x in factual if x["mode"] == mode), "cases": len(rows)}
                               for mode in sorted({x["mode"] for x in factual})},
                   "answer_transfer_donor_changes": sum(x["answer_transfer_donor_greedy"] == x["answer_transfer_expected"] for x in donors),
                   "actual_forwards": counter["forwards"], "runtime_seconds": time.perf_counter() - started,
                   "peak_rss_bytes": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
        output.write_text(json.dumps(summary, indent=2) + "\n")
        print(json.dumps(summary, indent=2))
    finally:
        handle.remove()


def main():
    p = argparse.ArgumentParser()
    p.add_argument("phase", choices=("development_baseline", "patch_smoke", "screen", "holdout_baseline", "holdout"))
    args = p.parse_args()
    frozen = json.loads((OUT / "FROZEN_PROTOCOL.json").read_text())
    if digest(cases()) != frozen["dataset_sha256"] or not json.loads((OUT / "gate.json").read_text())["passes"]:
        raise RuntimeError("freeze_or_gate_failed")
    if args.phase == "development_baseline":
        baseline("development")
    elif args.phase == "patch_smoke":
        smoke_patch()
    elif args.phase == "screen":
        screen()
    elif args.phase == "holdout_baseline":
        if not (OUT / "selection.json").exists():
            raise RuntimeError("selection_not_frozen")
        baseline("holdout")
    else:
        holdout()


if __name__ == "__main__":
    main()
