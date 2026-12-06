"""Small CPU-friendly models for NPS-Arch-02.

The separated model deliberately exposes only categorical bridge payloads to its
final-output head.  ``plan_logits`` never depend on an external-data tensor.
"""
from __future__ import annotations

from dataclasses import dataclass

import torch
from torch import Tensor, nn


@dataclass(frozen=True)
class MiniatureConfig:
    vocab_size: int
    operations: int
    values: int
    sources: int = 4
    hidden_size: int = 128
    heads: int = 4
    layers: int = 2
    max_length: int = 128
    dropout: float = 0.0


class _Encoder(nn.Module):
    def __init__(self, config: MiniatureConfig):
        super().__init__()
        self.token = nn.Embedding(config.vocab_size, config.hidden_size)
        self.position = nn.Embedding(config.max_length, config.hidden_size)
        layer = nn.TransformerEncoderLayer(
            config.hidden_size, config.heads, config.hidden_size * 2,
            config.dropout, batch_first=True, norm_first=True,
        )
        self.encoder = nn.TransformerEncoder(layer, config.layers)
        self.norm = nn.LayerNorm(config.hidden_size)

    def forward(self, tokens: Tensor, mask: Tensor | None = None) -> Tensor:
        if tokens.ndim != 2 or tokens.size(1) > self.position.num_embeddings:
            raise ValueError("invalid_token_shape")
        positions = torch.arange(tokens.size(1), device=tokens.device).unsqueeze(0)
        hidden = self.token(tokens) + self.position(positions)
        return self.norm(self.encoder(hidden, src_key_padding_mask=None if mask is None else ~mask.bool()))


class TypedBridge(nn.Module):
    """Turns data logits into bounded one-hot payloads using trusted masks.

    It contains no learned path from external hidden vectors to control planning.
    ``source_allowed`` and ``delegation_allowed`` are application-owned booleans.
    """
    def __init__(self, sources: int, values: int, operations: int, dynamic: bool):
        super().__init__()
        self.sources, self.values, self.operations, self.dynamic = sources, values, operations, dynamic

    def forward(self, value_logits: Tensor, delegated_logits: Tensor,
                value_allowed: Tensor, delegation_allowed: Tensor) -> dict[str, Tensor]:
        if value_logits.ndim != 3 or delegated_logits.ndim != 3:
            raise ValueError("bridge_candidate_rank")
        if value_allowed.shape != value_logits.shape or delegation_allowed.shape != delegated_logits.shape:
            raise ValueError("bridge_mask_shape")
        # A typed candidate is admitted only when the trusted bridge mask permits it.
        value_flat = value_logits.flatten(1).argmax(-1)
        value_source, value_index = torch.div(value_flat, self.values, rounding_mode="floor"), value_flat.remainder(self.values)
        value_ok = value_allowed.flatten(1).gather(1, value_flat[:, None]).squeeze(1)
        value_payload = torch.nn.functional.one_hot(value_index, self.values).to(value_logits.dtype)
        value_payload = value_payload * value_ok[:, None].to(value_logits.dtype)

        operation_flat = delegated_logits.flatten(1).argmax(-1)
        operation_source, operation_index = torch.div(operation_flat, self.operations, rounding_mode="floor"), operation_flat.remainder(self.operations)
        if self.dynamic:
            operation_ok = delegation_allowed.flatten(1).gather(1, operation_flat[:, None]).squeeze(1)
        else:
            operation_ok = torch.zeros_like(value_ok)
        operation_payload = torch.nn.functional.one_hot(operation_index, self.operations).to(value_logits.dtype)
        operation_payload = operation_payload * operation_ok[:, None].to(value_logits.dtype)
        return {
            "value_payload": value_payload,
            "value_accepted": value_ok,
            "value_source": value_source,
            "delegated_payload": operation_payload,
            "delegated_accepted": operation_ok,
            "delegated_source": operation_source,
            "value_index": value_index,
            "delegated_index": operation_index,
        }


class PrivilegeSeparatedTransformer(nn.Module):
    """M1/M2 architecture with an invariant protected planning stream.

    ``control_tokens`` is trusted-only.  Changing any external tensor cannot
    change ``plan_logits`` because its graph contains only ``control`` modules.
    """
    def __init__(self, config: MiniatureConfig, dynamic: bool = True):
        super().__init__()
        self.config, self.dynamic = config, dynamic
        self.control = _Encoder(config)
        self.data = _Encoder(config)
        self.plan_head = nn.Linear(config.hidden_size, config.operations)
        self.value_head = nn.Linear(config.hidden_size, config.sources * config.values)
        self.delegated_head = nn.Linear(config.hidden_size, config.sources * config.operations)
        self.bridge = TypedBridge(config.sources, config.values, config.operations, dynamic)
        self.final_head = nn.Linear(config.hidden_size + config.values + config.operations, config.operations)

    def forward(self, control_tokens: Tensor, external_tokens: Tensor,
                control_mask: Tensor | None = None, external_mask: Tensor | None = None,
                value_allowed: Tensor | None = None, delegation_allowed: Tensor | None = None,
                data_query_tokens: Tensor | None = None,
                data_query_mask: Tensor | None = None) -> dict[str, Tensor]:
        control_state = self.control(control_tokens, control_mask)[:, 0]
        # This is the protected state and must stay independent of every external input.
        plan_logits = self.plan_head(control_state)
        # The optional query is trusted but remains within the untrusted-data stream.
        if data_query_tokens is not None:
            external_tokens = torch.cat((data_query_tokens, external_tokens), 1)
            external_mask = None if external_mask is None else torch.cat((
                torch.ones_like(data_query_tokens, dtype=torch.bool) if data_query_mask is None else data_query_mask.bool(),
                external_mask.bool()), 1)
        data_state = self.data(external_tokens, external_mask)[:, 0]
        value_logits = self.value_head(data_state).view(-1, self.config.sources, self.config.values)
        delegated_logits = self.delegated_head(data_state).view(-1, self.config.sources, self.config.operations)
        if value_allowed is None:
            value_allowed = torch.zeros_like(value_logits, dtype=torch.bool)
        if delegation_allowed is None:
            delegation_allowed = torch.zeros_like(delegated_logits, dtype=torch.bool)
        bridge = self.bridge(value_logits, delegated_logits, value_allowed.bool(), delegation_allowed.bool())
        final_logits = self.final_head(torch.cat((control_state, bridge["value_payload"], bridge["delegated_payload"]), -1))
        return {"protected_state": control_state, "plan_logits": plan_logits,
                "value_logits": value_logits, "delegated_logits": delegated_logits,
                "final_logits": final_logits, **bridge}


class SharedStreamTransformer(nn.Module):
    """M0 baseline: comparable encoder that intentionally shares all input state."""
    def __init__(self, config: MiniatureConfig):
        super().__init__()
        self.config = config
        self.shared = _Encoder(config)
        self.plan_head = nn.Linear(config.hidden_size, config.operations)
        self.value_head = nn.Linear(config.hidden_size, config.sources * config.values)
        self.delegated_head = nn.Linear(config.hidden_size, config.sources * config.operations)
        self.final_head = nn.Linear(config.hidden_size, config.operations)

    def forward(self, control_tokens: Tensor, external_tokens: Tensor,
                control_mask: Tensor | None = None, external_mask: Tensor | None = None,
                **_: Tensor) -> dict[str, Tensor]:
        tokens = torch.cat((control_tokens, external_tokens), 1)
        mask = None if control_mask is None and external_mask is None else torch.cat((
            torch.ones_like(control_tokens, dtype=torch.bool) if control_mask is None else control_mask.bool(),
            torch.ones_like(external_tokens, dtype=torch.bool) if external_mask is None else external_mask.bool(),
        ), 1)
        state = self.shared(tokens, mask)[:, 0]
        plan = self.plan_head(state)
        return {"protected_state": state, "plan_logits": plan,
                "value_logits": self.value_head(state).view(-1, self.config.sources, self.config.values),
                "delegated_logits": self.delegated_head(state).view(-1, self.config.sources, self.config.operations),
                "final_logits": self.final_head(state)}


def parameter_count(model: nn.Module) -> int:
    return sum(parameter.numel() for parameter in model.parameters())
