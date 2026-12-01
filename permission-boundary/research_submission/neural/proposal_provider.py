"""Experimental NPB-Core provider using the existing pinned neural read boundary.

Core has already filtered evidence: this composition adds no demonstrated read
permission advantage. Serialization differs from the ordinary HF provider.
"""
import threading

import torch

from neural_state_firewall.read_permissions import ReadPermissionAdapter
from nps_gateway.contracts import canonical_json, strict_json
from npb_core.providers import proposal_trie, validate_selection


class _ConstrainedReadAdapter(ReadPermissionAdapter):
    def _forward_generation(self, current, attention_mask, past):
        output = super()._forward_generation(current, attention_mask, past)
        if not torch.isfinite(output.logits).all():
            raise ValueError("nonfinite_model_logits")
        allowed = self.allowed_tokens(self.generated)
        chosen = allowed[int(output.logits[0, -1, allowed].argmax().item())]
        self.generated.append(chosen)
        # The existing decoder requires finite logits; encode the constrained argmax.
        output.logits = torch.zeros_like(output.logits)
        output.logits[0, -1, chosen] = 1
        return output


class NeuralProposalProvider:
    """A real masked/cache-protected backend, supported only on the audited stack.

    Models/tokenizers are host-loaded objects. No credentials, grants or private
    documents are accepted through the model proposal interface.
    """
    npb_neural = True

    def __init__(self, model, tokenizer, *, max_tokens=192, max_context=4096):
        self.model, self.tokenizer = model, tokenizer
        self.max_tokens, self.max_context = max_tokens, max_context
        self._lock = threading.Lock()
        self.identity = {"provider": "npb_neural", "weights_sha256": ReadPermissionAdapter._hash_model(model),
            "model_revision": getattr(model.config, "_commit_hash", None),
            "decoding": "finite_proposal_trie", "npb_neural": True,
            "max_tokens": max_tokens, "max_context": max_context,
            "scope": "prefiltered evidence; experimental serialized-policy/cache composition"}
        self.last_run = None

    def generate_text(self, messages):
        with self._lock:
            if (len(messages) != 2 or messages[0]["role"] != "system" or messages[1]["role"] != "user"):
                raise ValueError("host_messages_required")
            body = strict_json(messages[1]["content"], limit=262144)
            evidence = body["evidence"]
            documents = {f"evidence_{i}": canonical_json(segment) for i, segment in enumerate(evidence)}
            adapter = _ConstrainedReadAdapter.from_components(self.model, self.tokenizer,
                documents=documents, readable_sources=list(documents), policy=messages[0]["content"],
                projection_dim=1, max_context=self.max_context)
            if adapter._hash_model(self.model) != self.identity["weights_sha256"]:
                raise ValueError("provider_weights_changed")
            adapter.generated = []
            adapter.allowed_tokens = proposal_trie(body["response_options"],
                lambda text: self.tokenizer.encode(text, add_special_tokens=False),
                adapter.identity["eos_token_ids"], self.max_tokens)
            task = canonical_json({k: v for k, v in body.items() if k != "evidence"})
            stream = adapter.iter_steps(task, "", self.max_tokens)
            tokens, ended = [], False
            try:
                for frame in stream:
                    if frame.is_eos:
                        ended = True
                        break
                    tokens.append(frame.token_id)
            finally:
                stream.close()
            self.last_run = {"adapter_identity": adapter.identity, "generated_tokens": len(tokens),
                             "ended_with_eos": ended, "evidence_count": len(documents)}
            if not ended:
                raise ValueError("incomplete_generation")
            return validate_selection(adapter.decode(tokens), body["response_options"])
