"""Print reproducibility metadata for the finite NPB-Neural reference checks."""
from __future__ import annotations

import hashlib
import json
import platform
from pathlib import Path

from reference_model import SealedPrefixCache, forward, forward_cached


ROOT = Path(__file__).resolve().parent


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    tokens = ("policy", "secret", "public", "query", "next")
    readable = (True, False, True, True, True)
    changed = ("policy", "different-secret", "public", "query", "next")
    invariant = all([forward(tokens, readable, layers=n)[i] for i, public in enumerate(readable) if public]
                    == [forward(changed, readable, layers=n)[i] for i, public in enumerate(readable) if public]
                    for n in (1, 2, 3))
    baseline = forward(("policy", "public", "answer"), (True, True, True), positions="physical")[-1]
    inserted = forward(("policy", "secret", "public", "answer"), (True, False, True, True), positions="physical")[-1]
    cache = SealedPrefixCache(((1.0, 2.0, 3.0),))
    cache.prefix = ((0.0, 0.0, 0.0),)
    detected = False
    try:
        cache.verify()
    except RuntimeError:
        detected = True
    result = {
        "kind": "npb-neural-finite-reference-v1",
        "command": "python3 -m unittest -v test_reference_model && python3 run_reference.py",
        "python": platform.python_version(),
        "seed": "none: deterministic pure-Python arithmetic",
        "source_sha256": {name: sha256(ROOT / name) for name in ("reference_model.py", "test_reference_model.py", "run_reference.py")},
        "checks": {
            "cached_equals_full": forward(tokens, readable) == forward_cached(tokens, readable),
            "public_outputs_invariant_to_denied_values": invariant,
            "physical_position_shift_counterexample": baseline != inserted,
            "sealed_prefix_detects_mutation": detected,
        },
        "physical_position_counterexample": {"baseline_final_public_vector": baseline,
            "inserted_denied_slot_final_public_vector": inserted,
            "maximum_absolute_difference": max(abs(a-b) for a,b in zip(baseline, inserted))},
        "scope": "finite reference-model differential checks; not a proof about PyTorch, Transformers, or trained models",
    }
    assert all(result["checks"].values()), result
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
