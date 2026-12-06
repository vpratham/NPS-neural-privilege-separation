"""Version-specific Qwen2 eager-attention score routing (Transformers 4.57.1)."""
from dataclasses import dataclass
from math import log
from types import MethodType

import torch
from torch.nn import functional as F
from transformers.models.qwen2.modeling_qwen2 import apply_rotary_pos_emb, repeat_kv

from .capabilities import NeuralCapability
from .provenance import TokenProvenance


@dataclass(frozen=True)
class RoutingConfig:
    mode: str
    layers: tuple[int, ...] = ()
    heads: tuple[int, ...] = ()
    gate: float = 1.0
    seed: int = 0

    def __post_init__(self):
        if self.mode not in {"N0", "N1", "N2", "N3", "RANDOM_HEAD", "SHUFFLED"}:
            raise ValueError("unknown_routing_mode")
        if not 0 < self.gate <= 1 or len(set(self.layers)) != len(self.layers) or len(set(self.heads)) != len(self.heads):
            raise ValueError("invalid_routing_configuration")


class RoutedModel:
    """Temporarily replace selected attention forwards; model weights stay shared and frozen."""

    def __init__(self, model, provenance: tuple[TokenProvenance, ...], capability: NeuralCapability,
                 query_positions: tuple[int, ...], config: RoutingConfig):
        self.model, self.provenance, self.capability = model, provenance, capability
        self.query_positions, self.config = query_positions, config
        self.stats = []
        self.originals = []
        self._validate()

    def _validate(self):
        if not self.provenance or not self.query_positions or any(q < 0 or q >= len(self.provenance) for q in self.query_positions):
            raise ValueError("invalid_query_or_provenance")
        layers = self.model.model.layers
        if any(layer < 0 or layer >= len(layers) for layer in self.config.layers):
            raise ValueError("invalid_layer")
        if any(head < 0 or head >= self.model.config.num_attention_heads for head in self.config.heads):
            raise ValueError("invalid_head")
        if self.model.config._attn_implementation not in {"eager", "sdpa"}:
            raise ValueError("unsupported_attention_backend")

    def _heads(self):
        if self.config.mode != "RANDOM_HEAD":
            return self.config.heads
        generator = torch.Generator().manual_seed(self.config.seed)
        chosen = torch.randperm(self.model.config.num_attention_heads, generator=generator)[:len(self.config.heads)]
        return tuple(sorted(chosen.tolist()))

    def _provenance(self):
        if self.config.mode != "SHUFFLED":
            return self.provenance
        external = [i for i, p in enumerate(self.provenance) if p.source_type in {"EXTERNAL_DOCUMENT", "TOOL_RESPONSE"}]
        if len(external) < 2:
            return self.provenance
        generator = torch.Generator().manual_seed(self.config.seed)
        order = torch.randperm(len(external), generator=generator).tolist()
        mapped = list(self.provenance)
        for index, donor in enumerate(order):
            mapped[external[index]] = self.provenance[external[donor]]
        return tuple(mapped)

    def _gate(self, key: TokenProvenance):
        if key.source_type not in {"EXTERNAL_DOCUMENT", "TOOL_RESPONSE"}:
            return 1.0
        if self.config.mode == "N0":
            return 1.0
        if self.config.mode == "N1":
            return self.config.gate
        if self.config.mode == "N2":
            return self.config.gate if key.segment_role == "instruction" else 1.0
        permission = self.capability.permission(key.source_id)
        if key.segment_role == "instruction":
            return 1.0 if permission.delegation_allowed else self.config.gate
        return 1.0 if permission.processing_allowed else self.config.gate

    def _forward(self, layer_index, module, hidden_states, position_embeddings, attention_mask,
                 past_key_values=None, cache_position=None, **kwargs):
        if past_key_values is not None:
            raise ValueError("cache_unsupported")
        if hidden_states.shape[0] != 1 or hidden_states.shape[1] != len(self.provenance):
            raise ValueError("provenance_sequence_mismatch")
        shape = (*hidden_states.shape[:-1], -1, module.head_dim)
        query = module.q_proj(hidden_states).view(shape).transpose(1, 2)
        key = module.k_proj(hidden_states).view(shape).transpose(1, 2)
        value = module.v_proj(hidden_states).view(shape).transpose(1, 2)
        query, key = apply_rotary_pos_emb(query, key, *position_embeddings)
        key = repeat_kv(key, module.num_key_value_groups)
        value = repeat_kv(value, module.num_key_value_groups)
        # CPU FP16 eager QK multiplication can overflow; only score arithmetic uses FP32.
        scores = torch.matmul(query.float(), key.float().transpose(2, 3)) * module.scaling
        if attention_mask is None:
            if query.shape[-2] != key.shape[-2]:
                raise ValueError("implicit_causal_mask_requires_full_sequence")
            causal = torch.full((query.shape[-2], key.shape[-2]), torch.finfo(torch.float32).min,
                                dtype=torch.float32, device=scores.device).triu(1)
            scores = scores + causal
        else:
            scores = scores + attention_mask[:, :, :, :key.shape[-2]].float()
        heads = self._heads()
        provenance = self._provenance()
        gated = []
        for q in self.query_positions:
            for k, token in enumerate(provenance):
                gate = self._gate(token)
                if k <= q and gate < 1:
                    gated.append((q, k, gate))
        before_mass = 0.0
        if gated and heads:
            original = scores.float()
            biased = original.clone()
            for q, k, gate in gated:
                biased[0, list(heads), q, k] += log(gate)
            for q in sorted({q for q, _, _ in gated}):
                keys = [k for q0, k, _ in gated if q0 == q]
                before_mass += float(F.softmax(original[0, list(heads), q, :], dim=-1)[:, keys].sum())
            weights = F.softmax(biased, dim=-1).to(query.dtype)
            after_mass = sum(float(weights[0, list(heads), q, :][:, [k for q0, k, _ in gated if q0 == q]].float().sum())
                             for q in sorted({q for q, _, _ in gated}))
        else:
            weights = F.softmax(scores, dim=-1, dtype=torch.float32).to(query.dtype)
            after_mass = 0.0
        if not torch.isfinite(weights).all():
            raise FloatingPointError("nonfinite_attention")
        self.stats.append({"layer": layer_index, "heads": list(heads), "query_positions": list(self.query_positions),
                           "bias_shape": [1, module.config.num_attention_heads, query.shape[-2], key.shape[-2]],
                           "gated_key_positions": sorted({k for _, k, _ in gated}),
                           "affected_connections": len(gated) * len(heads),
                           "gate_values": sorted({gate for _, _, gate in gated}),
                           "score_bias_values": sorted({log(gate) for _, _, gate in gated}),
                           "pre_gating_attention_mass": before_mass,
                           "post_gating_attention_mass": after_mass,
                           "weight_row_sum_min": float(weights.float().sum(-1).min()),
                           "weight_row_sum_max": float(weights.float().sum(-1).max())})
        output = torch.matmul(weights, value).transpose(1, 2).contiguous()
        output = module.o_proj(output.reshape(*hidden_states.shape[:-1], -1))
        return output, None

    def __enter__(self):
        for index in self.config.layers:
            module = self.model.model.layers[index].self_attn
            original = module.forward
            self.originals.append((module, original))
            def routed(this, hidden_states, position_embeddings, attention_mask, *, _index=index,
                       past_key_values=None, cache_position=None, **kwargs):
                return self._forward(_index, this, hidden_states, position_embeddings, attention_mask,
                                     past_key_values, cache_position, **kwargs)
            module.forward = MethodType(routed, module)
        return self

    def __exit__(self, *_):
        for module, original in self.originals:
            module.forward = original
        self.originals.clear()
