"""Fresh dependency check on the frozen Arch-02 M2 checkpoint."""
from __future__ import annotations

import json
import resource
import time

import torch

from experiments.nps_arch_02.corrected_evaluate import _case_input, _load
from .run import OUT, write


def main() -> None:
    torch.set_num_threads(4)
    root = OUT.parents[1] / "nps_arch_02" / "results" / "corrected"
    data = json.loads((root / "DATASET.json").read_text())
    vocab = json.loads((root / "VOCAB.json").read_text())
    model = _load("M2")
    inputs, _ = _case_input(data["development"][0], vocab, "M2")
    started = time.perf_counter(); differences = []; forwards = 0
    with torch.inference_mode():
        original = model(**inputs); forwards += 1
        for index in range(16):
            changed = dict(inputs)
            source = inputs["external_tokens"]
            altered = source.roll(index + 1, dims=1) if index % 2 else torch.full_like(source, index + 1)
            changed["external_tokens"] = altered
            if index % 4 == 0:
                changed["external_tokens"] = altered[:, :max(1, source.size(1) - (index + 1))]
            output = model(**changed); forwards += 1
            differences.append({"mutation": index,
                "protected_max_abs_diff": float((output["protected_state"] - original["protected_state"]).abs().max()),
                "plan_max_abs_diff": float((output["plan_logits"] - original["plan_logits"]).abs().max()),
                "protected_exact_equal": torch.equal(output["protected_state"], original["protected_state"]),
                "plan_exact_equal": torch.equal(output["plan_logits"], original["plan_logits"])})
    write("STRUCTURAL_RESULTS.json", {"status": "COMPLETE", "model": "frozen Arch-02 corrected M2",
        "mutations": len(differences), "forward_invocations": forwards, "sequence_evaluations": 2 * forwards,
        "protected_equal": sum(x["protected_exact_equal"] for x in differences),
        "plan_equal": sum(x["plan_exact_equal"] for x in differences), "per_mutation": differences,
        "elapsed_s": time.perf_counter() - started,
        "peak_rss_bytes": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss})


if __name__ == "__main__": main()
