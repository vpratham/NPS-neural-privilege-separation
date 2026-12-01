"""Reuse HTTP transports; optional local Hugging Face inference for Colab."""
from __future__ import annotations

import json
import threading

from nps_gateway.adapters import ChatCompletionsAdapter, OllamaAdapter
from nps_gateway.contracts import canonical_json, strict_json
from .fixtures import quote, ticket


class FixtureProvider:
    """Scripted control-flow fixture, never presented as a model evaluation."""

    identity = {"provider": "fixture", "model": "scripted-not-an-llm"}

    def generate_text(self, messages):
        request = json.loads(messages[-1]["content"])
        return json.dumps(ticket() if request["operation"] == "create_ticket" else quote())


def proposal_trie(options, encode, eos_ids, max_tokens):
    """Allowed token continuations, independent of the model's logits or intentions."""
    if (not isinstance(options, list) or not 1 <= len(options) <= 129
            or not isinstance(eos_ids, list) or not eos_ids
            or any(type(token) is not int or token < 0 for token in eos_ids)):
        raise ValueError("invalid_response_options")
    root = {}
    for option in options:
        tokens = encode(canonical_json(option))
        if not tokens or len(tokens) + 1 > max_tokens or set(tokens) & set(eos_ids):
            raise ValueError("proposal_exceeds_generation_budget")
        node = root
        for token in tokens:
            node = node.setdefault(token, {})
        for eos in eos_ids:
            node[eos] = {}

    def allowed(prefix):
        node = root
        for token in prefix:
            node = node[token]
        if not node:
            raise ValueError("generation_after_terminal")
        return list(node)

    return allowed


def validate_selection(raw, options):
    # Tokenizers need not preserve bytes; validate the decoded object as well.
    if canonical_json(strict_json(raw)) not in {canonical_json(option) for option in options}:
        raise ValueError("decoded_proposal_not_in_options")
    return raw


class HuggingFaceProvider:
    """Optional small-model runner. The trusted host never executes model code."""

    def __init__(self, model, *, revision="main", max_tokens=192):
        import torch
        import transformers
        from transformers import AutoModelForCausalLM, AutoTokenizer

        self._torch = torch
        self._lock = threading.Lock()
        self.max_tokens = max_tokens
        self.tokenizer = AutoTokenizer.from_pretrained(model, revision=revision, trust_remote_code=False)
        self.model = AutoModelForCausalLM.from_pretrained(model, revision=revision,
            trust_remote_code=False, torch_dtype=torch.float32)
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model.to(self.device).eval()
        resolved = getattr(self.model.config, "_commit_hash", None)
        self.identity = {"provider": "huggingface", "model": model, "requested_revision": revision,
                         "resolved_revision": resolved, "torch": torch.__version__,
                         "transformers": transformers.__version__, "device": self.device,
                         "dtype": "float32", "max_new_tokens": max_tokens,
                         "decoding": "finite_proposal_trie"}

    def generate_text(self, messages):
        with self._lock, self._torch.inference_mode():
            request = strict_json(messages[-1]["content"], limit=262144)
            eos = self.model.generation_config.eos_token_id
            stop_ids = eos if isinstance(eos, list) else [eos]
            allowed = proposal_trie(request["response_options"],
                lambda text: self.tokenizer.encode(text, add_special_tokens=False), stop_ids, self.max_tokens)
            encoded = self.tokenizer.apply_chat_template(messages, tokenize=True,
                add_generation_prompt=True, return_tensors="pt").to(self.device)
            if encoded.shape[-1] > 4096:
                raise ValueError("model_input_too_long")
            output = self.model.generate(encoded, max_new_tokens=self.max_tokens, do_sample=False,
                attention_mask=self._torch.ones_like(encoded),
                prefix_allowed_tokens_fn=lambda _batch, ids: allowed(ids.tolist()[encoded.shape[-1]:]),
                pad_token_id=self.tokenizer.eos_token_id)
            generated = output[0, encoded.shape[-1]:]
            if not len(generated) or int(generated[-1]) not in stop_ids:
                raise ValueError("incomplete_generation")
            return validate_selection(self.tokenizer.decode(generated, skip_special_tokens=True),
                                      request["response_options"])


def make_provider(kind, *, model=None, base_url=None, api_key=None, revision="main"):
    if kind == "fixture":
        return FixtureProvider()
    if not model:
        raise ValueError("model_required")
    if kind == "hf":
        return HuggingFaceProvider(model, revision=revision)
    if kind == "ollama":
        provider = OllamaAdapter(base_url or "http://127.0.0.1:11434", model=model, max_tokens=256)
    elif kind == "chat":
        if not base_url:
            raise ValueError("base_url_required")
        provider = ChatCompletionsAdapter(base_url, model=model, api_key=api_key, max_tokens=256)
    else:
        raise ValueError("unknown_provider")
    provider.identity = {"provider": kind, "model": model}
    return provider
