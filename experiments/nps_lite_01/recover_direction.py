"""Persist train-only direction inputs from a bounded verification pass."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import resource
import time

import numpy as np
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

from .run import Ledger, MODEL_DIR, RESULTS, _positions, _prompt, _run_forward


def main() -> None:
    if (RESULTS / "direction_recovery.json").exists():
        raise FileExistsError("direction_evidence_already_exists")
    started = time.perf_counter()
    torch.set_num_threads(4)
    rows = [json.loads(line) for line in (RESULTS / "dataset.jsonl").read_text().splitlines() if line]
    train = [row for row in rows if row["split"] == "train"]
    layer = int(json.loads((RESULTS / "results.json").read_text())["configuration"]["selected_layer"])
    tokenizer = AutoTokenizer.from_pretrained(MODEL_DIR, local_files_only=True)
    model = AutoModelForCausalLM.from_pretrained(MODEL_DIR, dtype=torch.float32, local_files_only=True).eval().to("cpu")
    prior = np.load(RESULTS / "selected_activations.npz")
    authorized, untrusted = {}, {}
    with Ledger(RESULTS / "execution_ledger.jsonl") as ledger:
        for row in train:
            prompt = _prompt(tokenizer, row)
            encoded, a_pos, u_pos, alpha_pos = _positions(tokenizer, prompt, row)
            with ledger.forward("train_direction_artifact_recovery", row["case_id"], int(encoded["input_ids"].shape[1])):
                _, captures = _run_forward(model, encoded)
            a = captures[layer][0, a_pos].numpy().astype(np.float32)
            u = captures[layer][0, u_pos].numpy().astype(np.float32)
            if not np.allclose(captures[layer][0, alpha_pos].numpy(), prior[f"{row['case_id']}_{layer}"], atol=1e-5, rtol=1e-5):
                raise RuntimeError("recovered_activation_mismatch")
            authorized[row["case_id"]] = a
            untrusted[row["case_id"]] = u
        total = ledger.sequences
        recovery_forwards = sum(row.get("event") == "RESERVE" and row.get("phase") == "train_direction_artifact_recovery" for row in ledger.rows)
    direction = (np.mean(list(authorized.values()), axis=0) - np.mean(list(untrusted.values()), axis=0)).astype(np.float32)
    np.save(RESULTS / "train_authority_direction.npy", direction)
    np.savez_compressed(RESULTS / "train_untrusted_activations.npz", **untrusted)
    report = {"selected_layer": layer, "train_cases": len(train), "direction_shape": list(direction.shape),
              "direction_l2_norm": float(np.linalg.norm(direction)),
              "direction_sha256": hashlib.sha256(direction.tobytes()).hexdigest(),
              "matched_original_probe_vectors": len(train), "additional_forwards": recovery_forwards,
              "repeated_or_failed_artifact_checks": recovery_forwards - len(train),
              "total_sequence_evaluations": total, "runtime_seconds": time.perf_counter() - started,
              "peak_rss_bytes": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    (RESULTS / "direction_recovery.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
