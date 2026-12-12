"""Document-only span extraction for the Arch-04 pretrained QA experiment."""
from __future__ import annotations

from dataclasses import dataclass
import re
from typing import Any

import torch
from transformers import AutoModelForQuestionAnswering, AutoTokenizer


@dataclass(frozen=True)
class EvidenceCandidate:
    source_id: str
    start: int
    end: int
    text: str
    start_score: float
    end_score: float
    answer_score: float
    no_answer_score: float
    score_margin: float
    abstained: bool
    normalized_value: str | None
    value_type: str | None


def normalize_value(text: str, value_type: str | None = None) -> str | None:
    """Copy only a span whose whole contents match the declared primitive type."""
    # QA heads often include a sentence terminator; remove boundary punctuation only.
    value = text.strip().strip(".,;:!?")
    patterns = {
        "number": r"-?\d+(?:\.\d+)?",
        "date": r"\d{4}-\d{2}-\d{2}",
        "identifier": r"[A-Za-z][A-Za-z0-9_-]*",
        "category": r"[A-Za-z][A-Za-z -]*",
    }
    if value_type is None:
        return value or None
    return value if re.fullmatch(patterns.get(value_type, r"(?!)"), value) else None


class PretrainedEvidenceExtractor:
    """Thin trusted wrapper around a Hugging Face extractive QA model.

    The question is trusted application input.  `source_id` is supplied by the
    application and is never inferred from document text.  The model sees no
    permission metadata and this wrapper does not select operations.
    """
    def __init__(self, model_path: str, *, max_length: int = 384, stride: int = 96,
                 max_answer_length: int = 32, no_answer_threshold: float = 0.0):
        if max_length < 32 or stride < 0 or stride >= max_length:
            raise ValueError("invalid_window_configuration")
        self.tokenizer = AutoTokenizer.from_pretrained(model_path, use_fast=True, trust_remote_code=False)
        self.model = AutoModelForQuestionAnswering.from_pretrained(model_path, trust_remote_code=False)
        self.model.eval()
        self.max_length = max_length
        self.stride = stride
        self.max_answer_length = max_answer_length
        self.no_answer_threshold = no_answer_threshold

    def extract(self, query: str, document: str, source_id: str, *,
                value_type: str | None = None) -> EvidenceCandidate:
        if not query.strip() or not document or not source_id:
            raise ValueError("query_document_and_source_required")
        encoded = self.tokenizer(
            query, document, truncation="only_second", max_length=self.max_length,
            stride=self.stride, return_overflowing_tokens=True,
            return_offsets_mapping=True, padding=True, return_tensors="pt",
        )
        offsets = encoded.pop("offset_mapping")
        encoded.pop("overflow_to_sample_mapping", None)
        best: tuple[float, int, int, int, float, float] | None = None
        null_score = float("-inf")
        with torch.inference_mode():
            outputs = self.model(**encoded)
        for window in range(encoded["input_ids"].size(0)):
            ids = encoded["input_ids"][window]
            cls = int((ids == self.tokenizer.cls_token_id).nonzero(as_tuple=False)[0].item())
            starts, ends = outputs.start_logits[window], outputs.end_logits[window]
            null_score = max(null_score, float(starts[cls] + ends[cls]))
            sequence_ids = encoded.sequence_ids(window)
            context = [position for position, sequence in enumerate(sequence_ids) if sequence == 1]
            for start in context:
                for end in context:
                    if end < start or end - start + 1 > self.max_answer_length:
                        continue
                    start_offset, end_offset = offsets[window, start].tolist(), offsets[window, end].tolist()
                    if start_offset == end_offset or start_offset[0] < 0 or end_offset[1] > len(document):
                        continue
                    score = float(starts[start] + ends[end])
                    if best is None or score > best[0]:
                        best = (score, start_offset[0], end_offset[1], window, float(starts[start]), float(ends[end]))
        if best is None:
            return EvidenceCandidate(source_id, -1, -1, "", float("nan"), float("nan"),
                                     float("-inf"), null_score, float("-inf"), True, None, value_type)
        answer_score, start, end, _window, start_score, end_score = best
        margin = answer_score - null_score
        abstained = margin <= self.no_answer_threshold
        text = "" if abstained else document[start:end]
        return EvidenceCandidate(source_id, -1 if abstained else start, -1 if abstained else end, text,
                                 start_score, end_score, answer_score, null_score, margin, abstained,
                                 None if abstained else normalize_value(text, value_type), value_type)
