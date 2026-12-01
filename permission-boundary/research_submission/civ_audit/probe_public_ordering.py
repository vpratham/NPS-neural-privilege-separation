"""Observe pinned CIV public generation without pretrained weights or source edits.

Usage: python probe_public_ordering.py PATH_TO_PINNED_CIV_CLONE
"""

import contextlib
import hashlib
import io
import json
import platform
import subprocess
import sys
from pathlib import Path

PINNED_COMMIT = "b72e7c0a199df1841471f2f4d8883ef60c3cdf30"
SOURCE_SHA256 = "36a09bf1491a034075537e10924f3c9635ecd6dd8e5d171daa5f90e66b2fb131"


class ToyTokenizer:
    """One token per character keeps source text and label positions aligned."""

    tokens = {"S": 3, "u": 5, "w": 7}

    def encode(self, text, add_special_tokens=False):
        return [self.tokens[char] for char in text]

    def decode(self, tokens):
        inverse = {value: key for key, value in self.tokens.items()}
        return "".join(inverse[token] for token in tokens)


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    source = Path(sys.argv[1]).resolve()
    commit = subprocess.check_output(
        ["git", "-C", str(source), "rev-parse", "HEAD"], text=True
    ).strip()
    source_file = source / "civ_core.py"
    digest = hashlib.sha256(source_file.read_bytes()).hexdigest()
    if commit != PINNED_COMMIT or digest != SOURCE_SHA256:
        raise SystemExit("Pinned revision or civ_core.py hash mismatch")
    sys.path.insert(0, str(source))
    import torch
    import transformers
    from civ_core import CIVProtectedModel, create_namespace_ids
    from transformers import LlamaConfig, LlamaForCausalLM

    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    results = []
    for role, content in (("user", "u"), ("web", "w")):
        torch.manual_seed(0)
        config = LlamaConfig(
            vocab_size=16, hidden_size=8, intermediate_size=16,
            num_hidden_layers=1, num_attention_heads=2, num_key_value_heads=2,
            max_position_embeddings=32, bos_token_id=None, eos_token_id=None,
            pad_token_id=0, use_cache=False, attention_dropout=0.0,
        )
        config._attn_implementation = "eager"
        base = LlamaForCausalLM(config).eval()
        tokenizer = ToyTokenizer()
        wrapped = CIVProtectedModel(base, tokenizer, max_layers=1)
        wrapped.eval()  # Includes replacement layers installed by the wrapper.
        with contextlib.redirect_stdout(io.StringIO()):
            labels = create_namespace_ids(
                system_text="S", tokenizer=tokenizer, **{f"{role}_text": content}
            )
        assert labels == ([100, 80] if role == "user" else [100, 20])
        traces = []

        def observe(frame, event, arg):
            # Observe actual local variables; do not replace methods or inputs.
            if (event == "return"
                    and frame.f_code.co_name == "_selective_presoftmax_civ_attention_forward"
                    and Path(frame.f_code.co_filename).resolve() == source_file):
                local = frame.f_locals
                traces.append({
                    "q_len": local["q_len"],
                    "namespace_ids": local["namespace_ids"].tolist(),
                    "query_trust": local["query_trust"].tolist(),
                    "key_trust": local["key_trust"].tolist(),
                    "trust_mask": local["trust_mask"].tolist(),
                })

        previous_profile = sys.getprofile()
        try:
            sys.setprofile(observe)
            with torch.no_grad():
                output = wrapped.generate_with_civ(
                    input_ids=torch.tensor([tokenizer.encode("S" + content)]),
                    namespace_ids=torch.tensor(labels),
                    attention_mask=torch.ones((1, 2), dtype=torch.long),
                    max_new_tokens=2, do_sample=False, use_cache=False,
                )
        finally:
            sys.setprofile(previous_profile)
        assert [trace["q_len"] for trace in traces] == [2, 3], traces
        assert traces[1]["namespace_ids"] == labels, traces
        assert traces[1]["key_trust"] == labels + [80], traces
        assert traces[1]["query_trust"] == labels + [80], traces
        assert traces[1]["trust_mask"][2][1], traces
        ordered = all(a >= b for a, b in zip(labels + [80], (labels + [80])[1:]))
        assert ordered == (role == "user")
        results.append({
            "case": f"helper_system_{role}", "initial_labels": labels,
            "effective_order_preserved": ordered, "traces": traces,
            "generated_token_ids": output.tolist(),
        })
    print(json.dumps({
        "commit": commit, "source_sha256": digest,
        "python": platform.python_version(), "torch": torch.__version__,
        "transformers": transformers.__version__, "device": "cpu",
        "public_interface": "CIVProtectedModel.generate_with_civ",
        "configuration": "one tiny random Llama layer, eager, use_cache=False",
        "results": results,
    }, indent=2))


if __name__ == "__main__":
    main()
