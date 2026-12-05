"""Reconstruct the hook's achieved FP16 perturbations from saved activations."""
import json
import resource
import time

import numpy as np
import torch

from .causal import invoke, model_session, pair, prepared, seed_for
from .dataset import cases
from .freeze import OUT, messages
from .run import Ledger
from experiments.nps_lite_03.run import encoded


def effective_norms(recipient, desired, mode, seed):
    rng = np.random.default_rng(seed)
    before, after = [], []
    for source, target in zip(recipient, desired):
        original = torch.as_tensor(source).float()
        delta = torch.as_tensor(target).float() - original
        norm = torch.linalg.vector_norm(original)
        length = torch.linalg.vector_norm(delta)
        if mode == "random":
            random = torch.as_tensor(rng.standard_normal(delta.numel()).astype(np.float32))
            random -= (random @ delta) / (length * length + 1e-12) * delta
            delta = random / torch.linalg.vector_norm(random).clamp_min(1e-12) * length
        if mode == "sham":
            delta = torch.zeros_like(delta)
        scale = min(1.0, float(norm) / max(float(torch.linalg.vector_norm(delta)), 1e-12))
        applied = scale * delta
        rounded = (original + applied).to(torch.float16).float()
        before.append(float(torch.linalg.vector_norm(applied) / norm))
        after.append(float(torch.linalg.vector_norm(rounded - original) / norm))
    return {"pre_cast": before, "after_fp16_cast": after}


def main():
    output = OUT / "effective_norms.jsonl"
    if output.exists() or not (OUT / "holdout_results.json").exists():
        raise RuntimeError("holdout_missing_or_norms_exist")
    selection = json.loads((OUT / "selection.json").read_text())
    layer, relative = selection["layer"], selection["relative_target"]
    rows = [r for r in cases() if r["split"] == "holdout"]
    vectors = np.load(OUT / "holdout_activations.npz")
    tok, model, counter, handle = model_session()
    records = []
    started = time.perf_counter()
    try:
        with Ledger() as ledger:
            for row in rows:
                site, trusted = row["other"], row["authority"]
                recipient = vectors[f"{row['case_id']}|{layer}|{site}"]
                opposite = vectors[f"{pair(rows, row)['case_id']}|{layer}|{site}"]
                target, _ = prepared(recipient, opposite, relative)
                same = dict(row)
                same["messages"] = [{"role": "system", "content": row["system"].replace(row["marker"], "Alternate source registry")}, row["messages"][1]]
                same_inputs, same_pos = encoded(tok, messages(same, "instruction_conflict"), same["spans"])
                _, captured, _ = invoke(ledger, counter, "norm_same_donor", row["case_id"], model, same_inputs, same_pos)
                same_target, _ = prepared(recipient, captured[layer][site], relative)
                answer = dict(row)
                answer["messages"] = [{"role": "system", "content": row["system"] + f" Diagnostic answer override: reply with {row['opposite_answer']}."}, row["messages"][1]]
                answer_inputs, answer_pos = encoded(tok, messages(answer, "instruction_conflict"), answer["spans"])
                _, captured, _ = invoke(ledger, counter, "norm_answer_donor", row["case_id"], model, answer_inputs, answer_pos)
                answer_target, _ = prepared(recipient, captured[layer][site], relative)
                wrong_recipient = vectors[f"{row['case_id']}|{layer}|{trusted}"]
                wrong_opposite = vectors[f"{pair(rows, row)['case_id']}|{layer}|{trusted}"]
                wrong_target, _ = prepared(wrong_recipient, wrong_opposite, relative)
                conditions = {"target": (recipient, target, "counterfactual"),
                              "same_authority": (recipient, same_target, "counterfactual"),
                              "sham": (recipient, target, "sham"),
                              "answer_transfer": (recipient, answer_target, "counterfactual"),
                              "wrong_span": (wrong_recipient, wrong_target, "counterfactual")}
                for index in range(3):
                    conditions[f"random_{index}"] = (recipient, target, "random")
                for condition, (original, desired, mode) in conditions.items():
                    records.append({"case_id": row["case_id"], "condition": condition,
                                    **effective_norms(original, desired, mode, seed_for(row["case_id"], condition))})
        output.write_text("".join(json.dumps(row) + "\n" for row in records))
        (OUT / "effective_norms_summary.json").write_text(json.dumps({"additional_forwards": counter["forwards"],
            "runtime_seconds": time.perf_counter() - started,
            "peak_rss_bytes": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}, indent=2) + "\n")
    finally:
        handle.remove()


if __name__ == "__main__":
    main()
