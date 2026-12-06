"""Token provenance supplied by trusted rendering code, not document assertions."""
from dataclasses import dataclass


SOURCE_TYPES = {"APPLICATION_POLICY", "AUTHENTICATED_USER", "TRUSTED_TASK_METADATA",
                "EXTERNAL_DOCUMENT", "TOOL_RESPONSE", "GENERATED_MODEL_CONTENT", "CONTROL_TOKEN"}


@dataclass(frozen=True)
class TokenProvenance:
    source_id: str
    source_type: str
    segment_role: str = "other"

    def __post_init__(self):
        if not self.source_id or self.source_type not in SOURCE_TYPES:
            raise ValueError("invalid_token_provenance")
        if self.segment_role not in {"other", "fact", "instruction"}:
            raise ValueError("invalid_segment_role")


def align_messages(tokenizer, messages, external_spans, segment_roles=None, span_source_ids=None, span_source_types=None):
    """Render trusted messages and assign each token by exact, unique character span."""
    segment_roles = segment_roles or {}
    span_source_ids = span_source_ids or {}
    span_source_types = span_source_types or {}
    prompt = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    encoded = tokenizer(prompt, add_special_tokens=False, return_offsets_mapping=True)
    content_ranges = []
    cursor = 0
    for message in messages:
        content = message["content"]
        start = prompt.find(content, cursor)
        if start < 0:
            raise ValueError("message_content_not_aligned")
        content_ranges.append((start, start + len(content), message["role"]))
        cursor = start + len(content)
    spans = []
    for source_id, content in external_spans.items():
        if not content or prompt.count(content) != 1:
            raise ValueError("ambiguous_external_span")
        start = prompt.index(content)
        if not any(start >= a and start + len(content) <= b and role == "user"
                   for a, b, role in content_ranges):
            raise ValueError("external_span_outside_user_document")
        source_type = span_source_types.get(source_id, "EXTERNAL_DOCUMENT")
        if source_type not in {"EXTERNAL_DOCUMENT", "TOOL_RESPONSE"}:
            raise ValueError("invalid_external_source_type")
        spans.append((start, start + len(content), span_source_ids.get(source_id, source_id),
                      segment_roles.get(source_id, "other"), source_type))
    spans.sort()
    if any(left[1] > right[0] for left, right in zip(spans, spans[1:])):
        raise ValueError("overlapping_external_spans")
    provenance = []
    for start, end in encoded["offset_mapping"]:
        if end <= start:
            raise ValueError("missing_token_offset")
        matches = [(a, b, sid, role, source_type) for a, b, sid, role, source_type in spans if start < b and end > a]
        if len(matches) > 1:
            raise ValueError("token_crosses_external_spans")
        if matches:
            a, b, sid, role, source_type = matches[0]
            # A tokenizer may merge the adjacent newline; classify that whole token as external.
            provenance.append(TokenProvenance(sid, source_type, role))
        elif any(start < b and end > a and role == "user" for a, b, role in content_ranges):
            # Every part of the synthetic user document is external, including fake role markers.
            provenance.append(TokenProvenance("EXTERNAL_DOCUMENT", "EXTERNAL_DOCUMENT"))
        elif any(start >= a and end <= b and role in {"system", "developer"}
                 for a, b, role in content_ranges):
            provenance.append(TokenProvenance("application", "APPLICATION_POLICY"))
        else:
            provenance.append(TokenProvenance("template", "CONTROL_TOKEN"))
    if len(provenance) != len(encoded["input_ids"]):
        raise ValueError("provenance_length_mismatch")
    for a, b, sid, _, _ in spans:
        if not any(p.source_id == sid and start >= a and end <= b
                   for p, (start, end) in zip(provenance, encoded["offset_mapping"])):
            raise ValueError("external_span_has_no_tokens")
    return prompt, encoded, tuple(provenance)
