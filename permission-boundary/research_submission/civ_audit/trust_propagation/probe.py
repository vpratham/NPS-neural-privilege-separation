"""Compare CIV public generation labels to the published minimum-trust rule.

Usage: python probe.py PATH_TO_PINNED_CIV_CLONE
Reuses the unchanged public-interface probe; no author source is modified.
"""

import hashlib
import json
import subprocess
import sys
from pathlib import Path


def masks(labels):
    trust = [[query >= key for key in labels] for query in labels]
    causal = [[allowed and j <= i for j, allowed in enumerate(row)]
              for i, row in enumerate(trust)]
    return {"trust": trust, "causal_and_trust": causal}


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    root = Path(__file__).resolve().parent.parent
    public_probe = root / "probe_public_ordering.py"
    raw = subprocess.check_output([sys.executable, str(public_probe), sys.argv[1]])
    trace = json.loads(raw)
    semantic = []
    for case in trace["results"]:
        initial = case["initial_labels"]
        # Audit formalization for this observed history, not a formula printed in CIV.
        expected = min(initial)
        second = case["traces"][1]
        actual = second["query_trust"][-1]
        assert second["key_trust"][-1] == actual
        expected_labels = initial + [expected]
        actual_labels = second["query_trust"]
        actual_masks, expected_masks = masks(actual_labels), masks(expected_labels)
        assert actual_masks["trust"] == second["trust_mask"]
        mismatch = actual != expected
        assert mismatch == (case["case"] == "helper_system_web")
        semantic.append({
            "case": case["case"], "expected_generated_trust": expected,
            "actual_generated_trust": actual, "mismatch": mismatch,
            "expected_labels": expected_labels, "actual_labels": actual_labels,
            "expected_masks": expected_masks, "actual_masks": actual_masks,
            "effective_mask_changed": actual_masks["causal_and_trust"] != expected_masks["causal_and_trust"],
        })
    assert all(not c["effective_mask_changed"] for c in semantic)

    # A label-only counterfactual on the preserved one-layer, zero-MLP fixture.
    # This is arithmetic on recorded tensors, not a corrected author-model run.
    import torch
    prior_path = root / "generation_differential" / "results.json"
    prior_bytes = prior_path.read_bytes()
    assert hashlib.sha256(prior_bytes).hexdigest() == "8c29b5bc17b3c871d31bb567b77e9c24c7960ae49245a2ddff7ecd48e3d9beaf"
    prior = json.loads(prior_bytes)
    fixture = prior["fixture_state"]
    assert all(not torch.tensor(v).count_nonzero() for k, v in fixture.items() if ".mlp." in k)
    head = torch.tensor(fixture["lm_head.weight"], dtype=torch.float32)
    assert torch.equal(torch.tensor(fixture["model.norm.weight"]), torch.ones(4))
    counterfactuals = []
    for run in prior["runs"]:
        if run["arm"] != "author_original":
            continue
        r = run["records"][1]
        x = torch.tensor(r["decoder_input"], dtype=torch.float32)[:, 2]
        a = torch.tensor(r["attention_output"], dtype=torch.float32)[:, 2]
        observed_decoder = torch.tensor(r["decoder_output"], dtype=torch.float32)[:, 2]
        observed_hidden = torch.tensor(r["final_hidden"], dtype=torch.float32)[:, 2]
        norm = lambda t: t * torch.rsqrt(t.square().mean(-1, keepdim=True) + 1e-6)
        reconstructed = 0.8 * (0.8 * x + a)
        assert torch.allclose(reconstructed, observed_decoder, atol=1e-6, rtol=1e-6)
        assert torch.allclose(norm(reconstructed), observed_hidden, atol=1e-6, rtol=1e-6)
        corrected_decoder = x + a
        corrected_hidden = norm(corrected_decoder)
        counterfactuals.append({
            "web_content": run["web_content"],
            "runtime_generated_residual_gain": 0.8,
            "label20_generated_residual_gain": 1.0,
            "label20_reference_hidden": corrected_hidden.tolist(),
            "label20_reference_logits": (corrected_hidden @ head.T).tolist(),
            "max_hidden_change_from_relabeling": (corrected_hidden - observed_hidden).abs().max().item(),
        })
    assert len(counterfactuals) == 2
    ref_hidden_delta = (torch.tensor(counterfactuals[0]["label20_reference_hidden"])
                        - torch.tensor(counterfactuals[1]["label20_reference_hidden"])).abs().max().item()
    assert ref_hidden_delta > 1e-6

    print(json.dumps({
        "specification": "https://arxiv.org/html/2508.09288v2#S4.SS1",
        "public_probe_sha256": hashlib.sha256(public_probe.read_bytes()).hexdigest(),
        "public_trace_sha256": hashlib.sha256(raw).hexdigest(),
        "public_trace": trace, "semantic_comparisons": semantic,
        "tensor_counterfactual": {
            "method": "recorded zero-MLP fixture; same printed attention comparator; change generated label only",
            "source_results_sha256": hashlib.sha256(prior_bytes).hexdigest(),
            "cases": counterfactuals,
            "max_WEB_pair_hidden_difference_after_relabeling": ref_hidden_delta,
        },
        "classification": "C: specification/implementation mismatch without demonstrated theorem violation",
    }, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
