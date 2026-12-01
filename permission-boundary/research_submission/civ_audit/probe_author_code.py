"""Run the two-token witness on the pinned CIV attention class, without model weights.

Usage: python probe_author_code.py PATH_TO_PINNED_CIV_CLONE
"""

import json
import subprocess
import sys
from pathlib import Path

PINNED_COMMIT = "b72e7c0a199df1841471f2f4d8883ef60c3cdf30"


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    source = Path(sys.argv[1]).resolve()
    commit = subprocess.check_output(
        ["git", "-C", str(source), "rev-parse", "HEAD"], text=True
    ).strip()
    if commit != PINNED_COMMIT:
        raise SystemExit(f"Expected {PINNED_COMMIT}; found {commit}")

    sys.path.insert(0, str(source))
    import torch
    from transformers import LlamaConfig
    from civ_core import CIVAttention

    torch.manual_seed(0)
    config = LlamaConfig(
        hidden_size=2,
        intermediate_size=4,
        num_hidden_layers=1,
        num_attention_heads=1,
        num_key_value_heads=1,
        max_position_embeddings=16,
        attention_dropout=0.0,
    )
    model = CIVAttention(config, layer_idx=0).eval()
    with torch.no_grad():
        model.q_proj.weight.zero_()
        model.k_proj.weight.zero_()
        model.v_proj.weight.copy_(torch.eye(2))
        model.o_proj.weight.copy_(torch.eye(2))
        if model.v_proj.bias is not None:
            model.v_proj.bias.zero_()
        if model.o_proj.bias is not None:
            model.o_proj.bias.zero_()

    causal = torch.tensor([[[[0.0, float("-inf")], [0.0, 0.0]]]])
    trust = torch.tensor([[20, 100]])  # WEB then SYSTEM: low before high.
    results = []
    with torch.no_grad():
        for low in (1.0, 9.0):
            states = torch.tensor([[[low, 0.0], [7.0, 0.0]]])
            output, weights = model(
                states,
                attention_mask=causal,
                namespace_ids=trust,
                output_attentions=True,
                use_cache=False,
            )
            results.append(
                {
                    "low_value": low,
                    "high_output": output[0, 1].tolist(),
                    "high_attention_weights": weights[0, 0, 1].tolist(),
                }
            )

    assert results[0]["high_attention_weights"] == [0.5, 0.5], results
    assert results[1]["high_attention_weights"] == [0.5, 0.5], results
    assert abs(results[1]["high_output"][0] - results[0]["high_output"][0] - 4.0) < 1e-6, results
    print(json.dumps({"commit": commit, "torch": torch.__version__, "results": results}, indent=2))


if __name__ == "__main__":
    main()
