"""Tiny random-weight backend integration, not a pretrained utility evaluation."""
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "permission-boundary"))

import torch
from transformers import Qwen2Config, Qwen2ForCausalLM
from nps_gateway.contracts import canonical_json
from proposal_provider import NeuralProposalProvider


class CharacterTokenizer:
    chat_template = "npb-reference-ascii-v1"
    identity = "npb-reference-ascii-v1"
    eos_token_id = 0
    all_special_ids = [0]

    def encode(self, text, **kwargs):
        return list(text.encode("ascii"))

    def decode(self, ids, **kwargs):
        return bytes(x for x in ids if x != 0).decode("ascii")

    def apply_chat_template(self, messages, *, tokenize, add_generation_prompt, **kwargs):
        text = "".join("<" + m["role"] + ">" + m["content"] + "</end>" for m in messages)
        if add_generation_prompt:
            text += "<assistant>"
        return torch.tensor([self.encode(text)]) if tokenize else text


class NeuralProviderTests(unittest.TestCase):
    def setUp(self):
        torch.set_num_threads(1)
        torch.manual_seed(53)
        config = Qwen2Config(vocab_size=128, hidden_size=16, intermediate_size=32,
            num_hidden_layers=2, num_attention_heads=2, num_key_value_heads=1,
            max_position_embeddings=2048, eos_token_id=0)
        config._attn_implementation = "eager"
        self.model = Qwen2ForCausalLM(config).eval()
        self.provider = NeuralProposalProvider(self.model, CharacterTokenizer(), max_context=2048)
        self.option = {"kind": "quote", "source_id": "public", "segment_id": "one"}
        self.messages = [{"role": "system", "content": "Choose a response option."},
            {"role": "user", "content": canonical_json({"task": "Quote public evidence",
                "response_options": [self.option],
                "evidence": [{"source_id": "public", "segment_id": "one", "text": "Public fact."}]})}]

    def test_real_neural_backend_generates_and_decodes_exact_candidate(self):
        self.assertEqual(self.provider.generate_text(self.messages), canonical_json(self.option))
        self.assertTrue(self.provider.last_run["ended_with_eos"])
        self.assertEqual(self.provider.last_run["adapter_identity"]["attention_backend"], "eager")
        self.assertTrue(all(not layer.self_attn._forward_pre_hooks for layer in self.model.model.layers))

    def test_missing_attention_mask_fails_before_proposal_release(self):
        def break_mask(module, args, kwargs):
            kwargs["attention_mask"] = None
            return args, kwargs
        handle = self.model.model.layers[1].self_attn.register_forward_pre_hook(break_mask, with_kwargs=True)
        try:
            with self.assertRaisesRegex(RuntimeError, "complete permission mask"):
                self.provider.generate_text(self.messages)
        finally:
            handle.remove()

    def test_provider_rejects_weight_drift_and_unsupported_backend(self):
        with torch.no_grad():
            next(self.model.parameters()).add_(0.01)
        with self.assertRaisesRegex(ValueError, "weights_changed"):
            self.provider.generate_text(self.messages)
        self.model.config._attn_implementation = "flash_attention_2"
        with self.assertRaisesRegex(ValueError, "eager or SDPA"):
            self.provider.generate_text(self.messages)


if __name__ == "__main__":
    unittest.main(verbosity=2)
