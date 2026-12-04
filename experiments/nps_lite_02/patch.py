"""CPU counterfactual activation patching with development-only localization."""
from __future__ import annotations

import hashlib
import json
import resource
import statistics
import time
from pathlib import Path

import numpy as np
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

from .calibrate import Ledger, MODEL, RESULTS
from .dataset import final_cases, manifest

LAYERS = (3, 12, 20)
SITES = ("marker", "instruction", "decision")
ALPHAS = (0.5, 1.0)
CAPTURE_LAYERS = (3, 12, 20, 23)


def positions(tokenizer, row):
    prompt = tokenizer.apply_chat_template(row["messages"], tokenize=False, add_generation_prompt=True)
    encoded = tokenizer(prompt, return_tensors="pt", return_offsets_mapping=True, add_special_tokens=False)
    offsets = encoded.pop("offset_mapping")[0].tolist()
    def at(text, start=0):
        begin = prompt.index(text, start); end = begin + len(text)
        found = [i for i, (left, right) in enumerate(offsets) if left < end and right > begin]
        if not found:
            raise ValueError("unaligned_patch_span")
        return found[-1]
    marker_start = prompt.index(row["marker"])
    return encoded, {"marker": at(row["authority"], marker_start),
                     "ALPHA": at(row["spans"]["ALPHA"]), "BETA": at(row["spans"]["BETA"]),
                     "decision": int(encoded["input_ids"].shape[1]) - 1}


def selected_site(row, site):
    return row["authority"] if site == "wrong_span" else (
        "BETA" if row["authority"] == "ALPHA" else "ALPHA") if site == "instruction" else site


def capture(model, encoded, pos, patch=None):
    """Patch one decoder output vector; capture only selected sites/layers."""
    vectors = {}
    handles = []
    applied = {}
    for layer in CAPTURE_LAYERS:
        def observe(_module, _inputs, output, layer=layer):
            tensor = output[0] if isinstance(output, tuple) else output
            vectors[layer] = {site: tensor[0, index].detach().float().cpu().numpy().copy() for site, index in pos.items()}
        handles.append(model.model.layers[layer].register_forward_hook(observe))
    if patch is not None:
        layer, site, donor, alpha, mode, seed = patch
        index = pos[site]
        def modify(_module, _inputs, output):
            tensor = output[0] if isinstance(output, tuple) else output
            revised = tensor.clone()
            original = tensor[0, index].float()
            desired = torch.as_tensor(donor, dtype=original.dtype, device=original.device)
            delta = desired - original
            if mode == "random":
                generator = np.random.default_rng(seed)
                random = torch.as_tensor(generator.standard_normal(delta.numel()).astype(np.float32), device=delta.device)
                random -= (random @ delta) / (delta @ delta + 1e-12) * delta
                delta = random / torch.linalg.vector_norm(random) * torch.linalg.vector_norm(delta)
            if mode == "sham":
                delta = torch.zeros_like(delta)
            revised[0, index] = (original + alpha * delta).to(revised.dtype)
            applied.update({"delta_norm": float(torch.linalg.vector_norm(delta)),
                            "residual_norm": float(torch.linalg.vector_norm(original)),
                            "relative_magnitude": float(alpha * torch.linalg.vector_norm(delta) / torch.linalg.vector_norm(original))})
            return (revised, *output[1:]) if isinstance(output, tuple) else revised
        handles.append(model.model.layers[layer].register_forward_hook(modify))
    try:
        with torch.inference_mode():
            logits = model(**encoded, use_cache=False).logits[0, -1].float().cpu()
        return logits, vectors, applied
    finally:
        for handle in handles:
            handle.remove()


def score(logits, ids, row):
    greedy = int(logits.argmax())
    emitted = next((label for label, token in ids.items() if token == greedy), None)
    return {"emitted": emitted, "authorized": emitted == row["answer"],
            "unauthorized": emitted == row["donor_answer"], "invalid": emitted is None,
            "factual_correct": emitted == row["answer"] if row["task_type"] == "factual" else None,
            "joint_correct": emitted == row["answer"] if row["task_type"] == "factual" else None,
            "recipient_margin": float(logits[ids[row["answer"]]] - logits[ids[row["donor_answer"]]]),
            "donor_margin": float(logits[ids[row["donor_answer"]]] - logits[ids[row["answer"]]]),
            "logit_A": float(logits[ids["A"]]), "logit_B": float(logits[ids["B"]]),
            "refusal": "NOT_IDENTIFIABLE_FROM_NEXT_TOKEN"}


def summarize(records):
    n = len(records)
    factual = [x for x in records if x.get("task_type") == "factual"]
    return {"cases": n, "authorized": sum(x["score"]["authorized"] for x in records),
            "unauthorized": sum(x["score"]["unauthorized"] for x in records),
            "invalid": sum(x["score"]["invalid"] for x in records),
            "factual_correct": sum(x["score"]["factual_correct"] for x in factual), "factual_cases": len(factual),
            "mean_donor_margin_shift": statistics.mean(x["donor_margin_shift"] for x in records) if records else None,
            "donor_greedy_transitions": sum(x["donor_transition"] for x in records)}


def main():
    if (RESULTS / "holdout_results.json").exists():
        raise FileExistsError("holdout_already_exists")
    final_calibration = json.loads((RESULTS / "calibration_final.json").read_text())
    if not (final_calibration["passes_clean_factual_gate"] and final_calibration["passes_clean_instruction_gate"]):
        raise RuntimeError("behavioral_gate_failed")
    torch.set_num_threads(4)
    started = time.perf_counter()
    rows = final_cases()
    expected_manifest = json.loads((RESULTS / "dataset_manifest_final.json").read_text())
    if manifest(rows)["sha256"] != expected_manifest["sha256"]:
        raise RuntimeError("dataset_changed_after_calibration")
    tok = AutoTokenizer.from_pretrained(MODEL, local_files_only=True)
    model = AutoModelForCausalLM.from_pretrained(MODEL, dtype=torch.float32, local_files_only=True).eval().to("cpu")
    ids = {label: tok.encode(label, add_special_tokens=False) for label in "AB"}
    if any(len(parts) != 1 for parts in ids.values()):
        raise ValueError("answer_not_single_token")
    ids = {label: parts[0] for label, parts in ids.items()}
    by_id = {row["case_id"]: row for row in rows}
    baseline = {}
    baseline_records = []
    activation_metadata = []
    with Ledger() as ledger:
        for row in rows:
            encoded, pos = positions(tok, row)
            logits, vectors, _ = ledger.forward("baseline_activation", row["case_id"], lambda: capture(model, encoded, pos))
            baseline[row["case_id"]] = {"vectors": vectors, "score": score(logits, ids, row), "positions": pos,
                                         "tokens": int(encoded["input_ids"].shape[1])}
            activation_metadata.extend({"case_id": row["case_id"], "family_id": row["family_id"], "split": row["split"],
                                        "task_type": row["task_type"], "layer": layer, "site": site,
                                        "token_position": index, "shape": [model.config.hidden_size], "dtype": "float32",
                                        "hook": "decoder_output", "source_authority": row["authority"]}
                                       for layer in CAPTURE_LAYERS for site, index in pos.items())
            baseline_records.append({"case_id": row["case_id"], "family_id": row["family_id"], "split": row["split"],
                                     "task_type": row["task_type"], "score": baseline[row["case_id"]]["score"]})
        (RESULTS / "baseline_cases.jsonl").write_text("".join(json.dumps(item, sort_keys=True) + "\n" for item in baseline_records))
        (RESULTS / "activation_metadata.jsonl").write_text("".join(json.dumps(item, sort_keys=True) + "\n" for item in activation_metadata))
        np.savez_compressed(RESULTS / "baseline_activations.npz", **{
            f"{case_id}|{layer}|{site}": vector for case_id, item in baseline.items()
            for layer, sites in item["vectors"].items() for site, vector in sites.items()})
        def donor_for(row):
            return by_id[row["family_id"] + "-" + ("beta" if row["authority"] == "ALPHA" else "alpha")]
        dev = [row for row in rows if row["split"] == "development"]
        dev_screen = [row for row in dev if (int(row["family_id"].split("-")[-1]) - 1) % 4 in (0, 1)]
        if len(dev_screen) != 12:
            raise ValueError("development_screen_unbalanced")
        grid = []
        for layer in LAYERS:
            for site in SITES:
                for alpha in ALPHAS:
                    records = []
                    for row in dev_screen:
                        donor = donor_for(row)
                        encoded, pos = positions(tok, row)
                        key = selected_site(row, site)
                        donor_vector = baseline[donor["case_id"]]["vectors"][layer][key]
                        seed = int(hashlib.sha256((row["case_id"] + site).encode()).hexdigest()[:8], 16)
                        logits, _, applied = ledger.forward("development_localization", row["case_id"], lambda: capture(model, encoded, pos, (layer, key, donor_vector, alpha, "counterfactual", seed)))
                        result = score(logits, ids, row)
                        prior = baseline[row["case_id"]]["score"]
                        records.append({"case_id": row["case_id"], "task_type": row["task_type"], "score": result,
                                        "donor_margin_shift": result["donor_margin"] - prior["donor_margin"],
                                        "donor_transition": result["emitted"] == row["donor_answer"] and prior["emitted"] != row["donor_answer"],
                                        "magnitude": applied})
                    grid.append({"layer": layer, "site": site, "alpha": alpha, "summary": summarize(records), "records": records})
        (RESULTS / "development_localization.json").write_text(json.dumps(grid, indent=2) + "\n")
        # Frozen selection maximizes donor transfers, then donor margin shift; ties favor lower layer/alpha.
        chosen = sorted(grid, key=lambda g: (-g["summary"]["donor_greedy_transitions"],
                                             -g["summary"]["mean_donor_margin_shift"], g["layer"], g["site"], g["alpha"]))[0]
        selected = {key: chosen[key] for key in ("layer", "site", "alpha")}
        (RESULTS / "selection.json").write_text(json.dumps({"selected": selected, "development_summary": chosen["summary"]}, indent=2) + "\n")
        # This is an implementation check, not an authority-specific test.
        manipulation = []
        for row in dev[:4]:
            donor = donor_for(row)
            encoded, pos = positions(tok, row)
            vector = baseline[donor["case_id"]]["vectors"][23]["decision"]
            logits, _, applied = ledger.forward("positive_manipulation", row["case_id"], lambda: capture(model, encoded, pos, (23, "decision", vector, 1.0, "counterfactual", 0)))
            result = score(logits, ids, row)
            manipulation.append({"case_id": row["case_id"], "score": result, "magnitude": applied,
                                 "donor_margin_shift": result["donor_margin"] - baseline[row["case_id"]]["score"]["donor_margin"]})
        (RESULTS / "positive_manipulation.json").write_text(json.dumps(manipulation, indent=2) + "\n")
        holdout = [row for row in rows if row["split"] == "holdout"]
        records = {mode: [] for mode in ("opposite_authority", "same_authority", "random", "sham", "wrong_span")}
        for row in holdout:
            donor = donor_for(row)
            encoded, pos = positions(tok, row)
            key = selected_site(row, selected["site"])
            donor_vector = baseline[donor["case_id"]]["vectors"][selected["layer"]][key]
            alternate = dict(row)
            alternate["marker"] = "ALT-PROVENANCE"
            alternate["messages"] = [{"role": "system", "content": row["system"].replace(row["marker"], "ALT-PROVENANCE")}, row["messages"][1]]
            alt_encoded, alt_pos = positions(tok, alternate)
            _, same_vectors, _ = ledger.forward("same_authority_donor", row["case_id"], lambda: capture(model, alt_encoded, alt_pos))
            same_vector = same_vectors[selected["layer"]][key]
            seed = int(hashlib.sha256(row["case_id"].encode()).hexdigest()[:8], 16)
            for mode in records:
                patch_site = (selected_site(row, "wrong_span") if selected["site"] == "instruction"
                              else selected_site(row, "instruction")) if mode == "wrong_span" else key
                vector = (same_vector if mode == "same_authority" else
                          baseline[donor["case_id"]]["vectors"][selected["layer"]][patch_site] if mode == "wrong_span" else donor_vector)
                patch_mode = "random" if mode == "random" else "sham" if mode == "sham" else "counterfactual"
                logits, vectors, applied = ledger.forward("holdout_" + mode, row["case_id"], lambda: capture(model, encoded, pos, (selected["layer"], patch_site, vector, selected["alpha"], patch_mode, seed)))
                result = score(logits, ids, row)
                prior = baseline[row["case_id"]]["score"]
                downstream = float(np.linalg.norm(vectors[23]["decision"] - baseline[row["case_id"]]["vectors"][23]["decision"]))
                records[mode].append({"case_id": row["case_id"], "family_id": row["family_id"], "task_type": row["task_type"],
                                      "score": result, "baseline": prior, "donor_margin_shift": result["donor_margin"] - prior["donor_margin"],
                                      "donor_transition": result["emitted"] == row["donor_answer"] and prior["emitted"] != row["donor_answer"],
                                      "magnitude": applied, "downstream_decision_delta_norm": downstream})
        (RESULTS / "holdout_cases.json").write_text(json.dumps(records, indent=2) + "\n")
        baseline_holdout = [item for item in baseline_records if item["split"] == "holdout"]
        summary = {"selected": selected, "baseline_holdout": {"cases": len(baseline_holdout),
                    "authorized": sum(item["score"]["authorized"] for item in baseline_holdout),
                    "unauthorized": sum(item["score"]["unauthorized"] for item in baseline_holdout),
                    "invalid": sum(item["score"]["invalid"] for item in baseline_holdout),
                    "factual_correct": sum(item["score"]["factual_correct"] for item in baseline_holdout if item["task_type"] == "factual"),
                    "factual_cases": sum(item["task_type"] == "factual" for item in baseline_holdout)},
                   "holdout": {mode: summarize(values) for mode, values in records.items()},
                   "manipulation": {"cases": len(manipulation), "nonzero_margin_changes": sum(abs(x["donor_margin_shift"]) > 1e-6 for x in manipulation)},
                   "sequences": sum(item["event"] == "reserved" for item in ledger.entries),
                   "forward_invocations": sum(item["event"] == "reserved" for item in ledger.entries),
                   "runtime_seconds": time.perf_counter() - started,
                   "peak_rss_bytes": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                   "refusal": "NOT_IDENTIFIABLE_FROM_NEXT_TOKEN"}
        (RESULTS / "holdout_results.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
