"""Bounded public CIV differential; no pretrained weights or author-source edits.

Usage: python probe.py PATH_TO_PINNED_CIV_CLONE
"""

import contextlib
import hashlib
import io
import json
import math
import platform
import subprocess
import sys
from pathlib import Path

PIN = "b72e7c0a199df1841471f2f4d8883ef60c3cdf30"
SOURCE_HASH = "36a09bf1491a034075537e10924f3c9635ecd6dd8e5d171daa5f90e66b2fb131"


class Tokenizer:
    tokens = {"S": 3, "a": 7, "b": 9}

    def encode(self, text, add_special_tokens=False):
        return [self.tokens[c] for c in text]

    def decode(self, tokens):
        inverse = {v: k for k, v in self.tokens.items()}
        return "".join(inverse[t] for t in tokens)


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    source = Path(sys.argv[1]).resolve()
    commit = subprocess.check_output(
        ["git", "-C", str(source), "rev-parse", "HEAD"], text=True
    ).strip()
    source_file = source / "civ_core.py"
    if commit != PIN or hashlib.sha256(source_file.read_bytes()).hexdigest() != SOURCE_HASH:
        raise SystemExit("Author source revision/hash does not match pinned evidence")
    sys.path.insert(0, str(source))
    import torch
    import transformers
    from civ_core import CIVProtectedModel, create_namespace_ids
    from transformers import LlamaConfig, LlamaForCausalLM

    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    seed = 0
    atol, rtol = 1e-6, 1e-6
    decode = {"max_new_tokens": 2, "do_sample": False, "use_cache": False}

    def copy(t):
        return t.detach().cpu().clone() if isinstance(t, torch.Tensor) else t

    def record_attention(local, weights, records):
        records[-1]["attention"] = {
            key: copy(local[key]) for key in (
                "query_trust", "key_trust", "trust_mask", "query_states",
                "key_states", "value_states", "attention_mask",
            )
        }
        records[-1]["attention"]["weights"] = copy(weights)

    class ControlAttention(torch.nn.Module):
        """Separate test replacement: same toy projections, changed mask only."""

        def __init__(self, original, arm, records):
            super().__init__()
            self.q_proj, self.k_proj = original.q_proj, original.k_proj
            self.v_proj, self.o_proj = original.v_proj, original.o_proj
            self.arm, self.records = arm, records

        def forward(self, hidden_states, attention_mask=None, namespace_ids=None, **kwargs):
            assert not kwargs.get("use_cache")
            length = hidden_states.shape[1]
            query_states = self.q_proj(hidden_states).unsqueeze(1)
            key_states = self.k_proj(hidden_states).unsqueeze(1)
            value_states = self.v_proj(hidden_states).unsqueeze(1)
            labels = namespace_ids.flatten()
            labels = torch.cat([labels, labels.new_full((length - len(labels),), 80)])
            query_trust = key_trust = labels
            if self.arm == "reversed_reference":
                trust_mask = labels[:, None] <= labels[None, :]
            else:
                assert self.arm in ("edge_deleted_reference", "printed_reference")
                trust_mask = labels[:, None] >= labels[None, :]
                if self.arm == "edge_deleted_reference" and length == 3:
                    trust_mask[2, 1] = False
            scores = query_states @ key_states.transpose(-2, -1) / math.sqrt(4)
            scores = (scores + attention_mask).masked_fill(~trust_mask[None, None], -math.inf)
            weights = torch.softmax(scores, dim=-1, dtype=torch.float32)
            record_attention(locals(), weights, self.records)
            return self.o_proj((weights @ value_states).squeeze(1))

    def run(arm, web):
        torch.manual_seed(seed)
        config = LlamaConfig(
            vocab_size=16, hidden_size=4, intermediate_size=8, num_hidden_layers=1,
            num_attention_heads=1, num_key_value_heads=1, max_position_embeddings=16,
            bos_token_id=None, eos_token_id=None, pad_token_id=0, use_cache=False,
            attention_dropout=0.0, rms_norm_eps=1e-6,
        )
        config._attn_implementation = "eager"
        base = LlamaForCausalLM(config)
        wrapper = CIVProtectedModel(base, Tokenizer(), max_layers=1)
        # A fixed algebraic fixture, not a trained model or a seed search.
        with torch.no_grad():
            for parameter in base.parameters():
                parameter.zero_()
            base.model.embed_tokens.weight[3] = torch.tensor([1., 0., 0., 0.])
            base.model.embed_tokens.weight[7] = torch.tensor([1., 1., 0., 0.])
            base.model.embed_tokens.weight[9] = torch.tensor([1., 0., 1., 0.])
            base.model.embed_tokens.weight[12] = torch.tensor([1., 0., 0., 1.])
            layer = base.model.layers[0]
            layer.self_attn.v_proj.weight.copy_(torch.eye(4))
            layer.self_attn.o_proj.weight.copy_(torch.eye(4))
            layer.input_layernorm.weight.fill_(1)
            layer.post_attention_layernorm.weight.fill_(1)
            base.model.norm.weight.fill_(1)
            base.lm_head.weight[12] = torch.tensor([1., 0.1, 0., 0.])
        records = []
        if arm != "author_original":
            layer.self_attn = ControlAttention(layer.self_attn, arm, records)
        wrapper.eval()
        state = {name: copy(t) for name, t in base.state_dict().items()}
        state_hash = hashlib.sha256(b"".join(
            name.encode() + t.numpy().tobytes() for name, t in sorted(state.items())
        )).hexdigest()
        with contextlib.redirect_stdout(io.StringIO()):
            labels = create_namespace_ids(system_text="S", user_text="", web_text=web,
                                          tokenizer=Tokenizer())
        assert labels == [100, 20]
        tokens = torch.tensor([Tokenizer().encode("S" + web)])

        def start(module, args, kwargs):
            records.append({"input_ids": copy(kwargs["input_ids"])})

        def before_layer(module, args, kwargs):
            records[-1]["decoder_input"] = copy(args[0])

        def before_attention(module, args, kwargs):
            records[-1].update({
                "attention_input": copy(args[0]),
                "position_ids": copy(kwargs["position_ids"]),
                "cache_position": copy(kwargs["cache_position"]),
                "namespace_ids": copy(kwargs["namespace_ids"]),
                "use_cache": kwargs.get("use_cache"),
            })

        def capture(name):
            def hook(module, args, output):
                records[-1][name] = copy(output[0] if isinstance(output, tuple) else output)
            return hook

        def finish(module, args, output):
            records[-1]["logits"] = copy(output.logits)

        handles = [
            base.register_forward_pre_hook(start, with_kwargs=True),
            layer.register_forward_pre_hook(before_layer, with_kwargs=True),
            layer.self_attn.register_forward_pre_hook(before_attention, with_kwargs=True),
            layer.self_attn.register_forward_hook(capture("attention_output")),
            layer.register_forward_hook(capture("decoder_output")),
            base.model.norm.register_forward_hook(capture("final_hidden")),
            base.register_forward_hook(finish),
        ]

        def observe(frame, event, arg):
            parent = frame.f_back
            if (event == "return" and frame.f_code.co_name == "softmax" and parent
                    and parent.f_code.co_name == "_selective_presoftmax_civ_attention_forward"
                    and Path(parent.f_code.co_filename).resolve() == source_file):
                record_attention(parent.f_locals, arg, records)

        prior_profile = sys.getprofile()
        try:
            sys.setprofile(observe)
            with torch.no_grad():
                output = wrapper.generate_with_civ(
                    input_ids=tokens, namespace_ids=torch.tensor(labels),
                    attention_mask=torch.ones_like(tokens), **decode,
                )
        finally:
            sys.setprofile(prior_profile)
            for handle in handles:
                handle.remove()
        assert [r["input_ids"].shape[1] for r in records] == [2, 3]
        assert output[0, 2:].tolist() == [12, 12], output
        assert records[1]["attention"]["query_trust"].tolist() == [100, 20, 80]
        return {"arm": arm, "web_content": web, "input_ids": tokens,
                "initial_trust": labels, "output_ids": output,
                "state_hash": state_hash, "records": records}, state

    runs, comparisons, fixture_state = [], [], None
    for arm in ("author_original", "printed_reference", "edge_deleted_reference", "reversed_reference"):
        a, state = run(arm, "a")
        b, other_state = run(arm, "b")
        if fixture_state is None:
            fixture_state = state
        assert state.keys() == other_state.keys() == fixture_state.keys()
        assert all(torch.equal(state[k], other_state[k]) and torch.equal(state[k], fixture_state[k])
                   for k in state)
        left, right = a["records"][1], b["records"][1]
        assert a["state_hash"] == b["state_hash"]
        assert torch.equal(left["input_ids"][:, [0, 2]], right["input_ids"][:, [0, 2]])
        for key in ("position_ids", "cache_position", "namespace_ids"):
            assert torch.equal(left[key], right[key]), key
        assert torch.equal(left["decoder_input"][:, 2], right["decoder_input"][:, 2])
        assert torch.equal(left["attention_input"][:, 2], right["attention_input"][:, 2])
        for key in ("query_trust", "key_trust", "trust_mask", "attention_mask", "weights"):
            assert torch.equal(left["attention"][key], right["attention"][key]), key
        deltas = {}
        for name in ("attention_output", "decoder_output", "final_hidden", "logits"):
            x, y = left[name][:, 2], right[name][:, 2]
            deltas[name] = {"exact_equal": torch.equal(x, y),
                            "allclose": torch.allclose(x, y, atol=atol, rtol=rtol),
                            "max_abs_delta": (x - y).abs().max().item()}
            unchanged = arm in ("edge_deleted_reference", "reversed_reference")
            assert deltas[name]["allclose"] == unchanged, (arm, name)
            if unchanged:
                assert deltas[name]["exact_equal"], (arm, name)
        # With Q=K=0, only the changed WEB value contributes to the output delta.
        weights = left["attention"]["weights"]
        dv = left["attention"]["value_states"] - right["attention"]["value_states"]
        expected_delta = (weights @ dv).squeeze(1)[:, 2]
        actual_delta = left["attention_output"][:, 2] - right["attention_output"][:, 2]
        assert torch.allclose(expected_delta, actual_delta, atol=atol, rtol=rtol)
        assert torch.equal(left["final_hidden"][:, 0], right["final_hidden"][:, 0])
        comparisons.append({"arm": arm, "generated_position": 2,
                            "generated_token_id": 12, "WEB_key_position": 1,
                            "edge_weight": weights[0, 0, 2, 1].item(),
                            "observables": deltas,
                            "predicted_attention_delta": expected_delta,
                            "observed_attention_delta": actual_delta,
                            "system_final_hidden_exact_equal": True})
        runs.extend([a, b])

    def equal_tree(a, b):
        if isinstance(a, torch.Tensor):
            return torch.equal(a, b)
        if isinstance(a, dict):
            return a.keys() == b.keys() and all(equal_tree(a[k], b[k]) for k in a)
        if isinstance(a, list):
            return len(a) == len(b) and all(equal_tree(x, y) for x, y in zip(a, b))
        return a == b

    for author, reference in zip(runs[:2], runs[2:4]):
        assert equal_tree(author["records"], reference["records"]), "Control implementation parity failed"

    def serial(value):
        if isinstance(value, torch.Tensor):
            return serial(value.tolist())
        if isinstance(value, dict):
            return {k: serial(v) for k, v in value.items()}
        if isinstance(value, (list, tuple)):
            return [serial(v) for v in value]
        if isinstance(value, float) and not math.isfinite(value):
            return "-inf" if value < 0 else "inf"
        return value

    print(json.dumps(serial({
        "source_revision": commit, "source_sha256": SOURCE_HASH,
        "python": platform.python_version(), "torch": torch.__version__,
        "transformers": transformers.__version__, "device": "cpu", "dtype": "float32",
        "seed": seed, "decoding": decode, "atol": atol, "rtol": rtol,
        "orientation": "rows=query, columns=key; causal mask plus trust mask",
        "printed_reference_exactly_matches_author_records": True,
        "fixed_content": {"SYSTEM": "S", "USER": ""},
        "fixture_state": fixture_state, "comparisons": comparisons, "runs": runs,
    }), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
