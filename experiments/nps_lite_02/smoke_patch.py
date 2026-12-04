"""Actual-tensor patching manipulation check before frozen localization."""
from __future__ import annotations

import json
import resource
import time

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

from .calibrate import Ledger, MODEL, RESULTS
from .dataset import final_cases
from .patch import capture, positions


def main():
    target = RESULTS / "patch_smoke.json"
    if target.exists():
        raise FileExistsError("patch_smoke_already_exists")
    torch.set_num_threads(4)
    started = time.perf_counter()
    rows = [row for row in final_cases() if row["split"] == "development"]
    recipient, donor = rows[0], rows[1]
    tok = AutoTokenizer.from_pretrained(MODEL, local_files_only=True)
    model = AutoModelForCausalLM.from_pretrained(MODEL, dtype=torch.float32, local_files_only=True).eval().to("cpu")
    recipient_input, recipient_positions = positions(tok, recipient)
    donor_input, donor_positions = positions(tok, donor)
    source = "BETA" if recipient["authority"] == "ALPHA" else "ALPHA"
    same_span_token = int(recipient_input["input_ids"][0, recipient_positions[source]]) == int(donor_input["input_ids"][0, donor_positions[source]])
    if not same_span_token:
        raise ValueError("instruction_token_misalignment")
    with Ledger() as ledger:
        baseline, _, _ = ledger.forward("patch_smoke_baseline", recipient["case_id"], lambda: capture(model, recipient_input, recipient_positions))
        _, donor_vectors, _ = ledger.forward("patch_smoke_donor", donor["case_id"], lambda: capture(model, donor_input, donor_positions))
        vector = donor_vectors[12][source]
        identity, _, identity_info = ledger.forward("patch_smoke_identity", recipient["case_id"], lambda: capture(model, recipient_input, recipient_positions, (12, source, vector, 0.0, "sham", 1)))
        patched, _, applied = ledger.forward("patch_smoke_counterfactual", recipient["case_id"], lambda: capture(model, recipient_input, recipient_positions, (12, source, vector, 1.0, "counterfactual", 1)))
    result = {"recipient_tokens": int(recipient_input["input_ids"].shape[1]), "donor_tokens": int(donor_input["input_ids"].shape[1]),
              "aligned_instruction_final_token": same_span_token,
              "identity_max_abs_logit_delta": float((baseline - identity).abs().max()),
              "patch_max_abs_logit_delta": float((baseline - patched).abs().max()),
              "identity": identity_info, "counterfactual": applied,
              "forward_invocations": 4, "sequence_evaluations": 4,
              "runtime_seconds": time.perf_counter() - started, "peak_rss_bytes": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    target.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))
    assert result["identity_max_abs_logit_delta"] == 0.0
    assert result["patch_max_abs_logit_delta"] > 0.0


if __name__ == "__main__":
    main()
