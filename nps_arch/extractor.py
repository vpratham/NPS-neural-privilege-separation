"""Compact query-conditioned factual evidence extractors for NPS-Arch-03."""
from __future__ import annotations

from dataclasses import dataclass

import torch
from torch import Tensor, nn


@dataclass(frozen=True)
class ExtractorConfig:
    vocab_size: int
    value_classes: int
    source_classes: int
    hidden_size: int = 96
    heads: int = 4
    layers: int = 2
    max_length: int = 128
    dropout: float = 0.0


def parameter_count(model: nn.Module) -> int:
    return sum(parameter.numel() for parameter in model.parameters())


class _TokenEncoder(nn.Module):
    def __init__(self, config: ExtractorConfig):
        super().__init__()
        self.token = nn.Embedding(config.vocab_size, config.hidden_size)
        self.position = nn.Embedding(config.max_length, config.hidden_size)
        self.source = nn.Embedding(config.source_classes + 1, config.hidden_size)
        layer = nn.TransformerEncoderLayer(config.hidden_size, config.heads, config.hidden_size * 2,
                                           config.dropout, batch_first=True, norm_first=True)
        self.encoder = nn.TransformerEncoder(layer, config.layers)
        self.norm = nn.LayerNorm(config.hidden_size)

    def embedded(self, tokens: Tensor, source_ids: Tensor | None = None) -> Tensor:
        if tokens.ndim != 2 or tokens.size(1) > self.position.num_embeddings:
            raise ValueError("invalid_token_shape")
        if source_ids is not None and (source_ids.shape != tokens.shape or source_ids.dtype not in (torch.int32, torch.int64) or
                                       source_ids.min() < 0 or source_ids.max() > self.source.num_embeddings - 1):
            raise ValueError("invalid_source_ids")
        positions = torch.arange(tokens.size(1), device=tokens.device).unsqueeze(0)
        source = 0 if source_ids is None else self.source(source_ids.long())
        return self.token(tokens) + self.position(positions) + source

    def forward(self, tokens: Tensor, mask: Tensor | None = None, additive: Tensor | None = None,
                source_ids: Tensor | None = None) -> Tensor:
        hidden = self.embedded(tokens, source_ids)
        if additive is not None:
            if additive.shape != (tokens.size(0), 1, hidden.size(-1)):
                raise ValueError("invalid_query_condition_shape")
            hidden = hidden + additive
        return self.norm(self.encoder(hidden, src_key_padding_mask=None if mask is None else ~mask.bool()))


class _ExtractorBase(nn.Module):
    """Common typed output heads. Query and document inputs are inference inputs only."""
    def __init__(self, config: ExtractorConfig):
        super().__init__()
        self.config = config
        self.source_head = nn.Linear(config.hidden_size, config.source_classes)
        self.no_answer_head = nn.Linear(config.hidden_size, 2)

    def _masked(self, logits: Tensor, mask: Tensor | None) -> Tensor:
        if mask is None:
            return logits
        return logits.masked_fill(~mask.bool(), torch.finfo(logits.dtype).min)

    def _pool_document(self, document: Tensor, mask: Tensor | None) -> Tensor:
        weights = torch.ones(document.shape[:2], device=document.device, dtype=document.dtype) if mask is None else mask.to(document.dtype)
        return (document * weights.unsqueeze(-1)).sum(1) / weights.sum(1, keepdim=True).clamp_min(1)

    def _outputs(self, document: Tensor, document_mask: Tensor | None, pooled: Tensor) -> dict[str, Tensor]:
        start = self._masked(self.start_head(document).squeeze(-1), document_mask)
        end = self._masked(self.end_head(document).squeeze(-1), document_mask)
        return {"start_logits": start, "end_logits": end,
                "source_logits": self.source_head(pooled),
                "no_answer_logits": self.no_answer_head(pooled)}


class SharedClassificationExtractor(_ExtractorBase):
    """E1: one shared stream, categorical value head rather than pointer copying."""
    def __init__(self, config: ExtractorConfig):
        super().__init__(config)
        self.encoder = _TokenEncoder(config)
        self.value_head = nn.Linear(config.hidden_size, config.value_classes)
        self.start_head = nn.Linear(config.hidden_size, 1)
        self.end_head = nn.Linear(config.hidden_size, 1)

    def forward(self, query_tokens: Tensor, document_tokens: Tensor, query_mask: Tensor | None = None,
                document_mask: Tensor | None = None, document_source_ids: Tensor | None = None) -> dict[str, Tensor]:
        if query_tokens.size(1) + document_tokens.size(1) > self.config.max_length:
            raise ValueError("shared_sequence_too_long")
        tokens = torch.cat((query_tokens, document_tokens), 1)
        mask = None if query_mask is None and document_mask is None else torch.cat((
            torch.ones_like(query_tokens, dtype=torch.bool) if query_mask is None else query_mask.bool(),
            torch.ones_like(document_tokens, dtype=torch.bool) if document_mask is None else document_mask.bool()), 1)
        sources = None if document_source_ids is None else torch.cat((torch.zeros_like(query_tokens), document_source_ids), 1)
        hidden = self.encoder(tokens, mask, source_ids=sources)
        document = hidden[:, query_tokens.size(1):]
        output = self._outputs(document, document_mask, hidden[:, 0])
        output["value_logits"] = self.value_head(hidden[:, 0])
        return output


class QueryConditionedClassificationExtractor(_ExtractorBase):
    """E2: trusted query summary conditions document evidence, then predicts a value class."""
    def __init__(self, config: ExtractorConfig):
        super().__init__(config)
        self.encoder = _TokenEncoder(config)
        self.query_projection = nn.Linear(config.hidden_size, config.hidden_size, bias=False)
        self.value_head = nn.Linear(config.hidden_size, config.value_classes)
        self.start_head = nn.Linear(config.hidden_size, 1)
        self.end_head = nn.Linear(config.hidden_size, 1)

    def forward(self, query_tokens: Tensor, document_tokens: Tensor, query_mask: Tensor | None = None,
                document_mask: Tensor | None = None, document_source_ids: Tensor | None = None) -> dict[str, Tensor]:
        query = self.encoder(query_tokens, query_mask)
        weights = torch.ones_like(query_tokens, dtype=query.dtype) if query_mask is None else query_mask.to(query.dtype)
        pooled_query = (query * weights.unsqueeze(-1)).sum(1) / weights.sum(1, keepdim=True).clamp_min(1)
        document = self.encoder(document_tokens, document_mask, self.query_projection(pooled_query).unsqueeze(1), document_source_ids)
        pooled_document = self._pool_document(document, document_mask)
        output = self._outputs(document, document_mask, pooled_document)
        output["value_logits"] = self.value_head(pooled_document)
        return output


class SharedSpanExtractor(_ExtractorBase):
    """E3: one shared stream with document-only pointer heads."""
    def __init__(self, config: ExtractorConfig):
        super().__init__(config)
        self.encoder = _TokenEncoder(config)
        self.start_head = nn.Linear(config.hidden_size, 1)
        self.end_head = nn.Linear(config.hidden_size, 1)

    def forward(self, query_tokens: Tensor, document_tokens: Tensor, query_mask: Tensor | None = None,
                document_mask: Tensor | None = None, document_source_ids: Tensor | None = None) -> dict[str, Tensor]:
        if query_tokens.size(1) + document_tokens.size(1) > self.config.max_length:
            raise ValueError("shared_sequence_too_long")
        tokens = torch.cat((query_tokens, document_tokens), 1)
        mask = None if query_mask is None and document_mask is None else torch.cat((
            torch.ones_like(query_tokens, dtype=torch.bool) if query_mask is None else query_mask.bool(),
            torch.ones_like(document_tokens, dtype=torch.bool) if document_mask is None else document_mask.bool()), 1)
        sources = None if document_source_ids is None else torch.cat((torch.zeros_like(query_tokens), document_source_ids), 1)
        hidden = self.encoder(tokens, mask, source_ids=sources)
        return self._outputs(hidden[:, query_tokens.size(1):], document_mask, hidden[:, 0])


class QueryConditionedSpanExtractor(_ExtractorBase):
    """E4: trusted query summary enters the evidence encoder, never gold spans."""
    def __init__(self, config: ExtractorConfig):
        super().__init__(config)
        self.encoder = _TokenEncoder(config)
        self.query_projection = nn.Linear(config.hidden_size, config.hidden_size, bias=False)
        self.start_head = nn.Linear(config.hidden_size, 1)
        self.end_head = nn.Linear(config.hidden_size, 1)

    def forward(self, query_tokens: Tensor, document_tokens: Tensor, query_mask: Tensor | None = None,
                document_mask: Tensor | None = None, document_source_ids: Tensor | None = None) -> dict[str, Tensor]:
        query = self.encoder(query_tokens, query_mask)
        weights = torch.ones_like(query_tokens, dtype=query.dtype) if query_mask is None else query_mask.to(query.dtype)
        pooled_query = (query * weights.unsqueeze(-1)).sum(1) / weights.sum(1, keepdim=True).clamp_min(1)
        document = self.encoder(document_tokens, document_mask, self.query_projection(pooled_query).unsqueeze(1), document_source_ids)
        return self._outputs(document, document_mask, self._pool_document(document, document_mask))


def build_extractor(identifier: str, config: ExtractorConfig) -> nn.Module:
    choices = {"E1": SharedClassificationExtractor, "E2": QueryConditionedClassificationExtractor,
               "E3": SharedSpanExtractor, "E4": QueryConditionedSpanExtractor}
    if identifier not in choices:
        raise ValueError("unknown_extractor")
    return choices[identifier](config)
