"""Declared-format deterministic evidence and capability reference for Arch-05.

This reference intentionally covers only explicit ``SOURCE: FIELD = VALUE``
and ``SOURCE reports FIELD as VALUE`` statements.  It never reads scoring
labels, offsets, or attack annotations.
"""
from __future__ import annotations

from dataclasses import dataclass
import re


@dataclass(frozen=True)
class ReferenceEvidence:
    value: str | None
    start: int
    end: int
    supported: bool
    reason: str


def _pattern(field: str) -> str:
    escaped = re.escape(field).replace(r"\ ", r"\s+")
    return rf"\b{escaped}\b\s*(?:=|:|is|as|of)\s*([^.;\n]+)"


def extract(row: dict) -> ReferenceEvidence:
    """Extract one unambiguous typed candidate from the declared source only."""
    required = {"query", "external_document", "source_id", "requested_field"}
    if required - row.keys():
        raise ValueError("missing_reference_input")
    source = re.escape(row["source_id"])
    field = _pattern(row["requested_field"])
    # Source attribution must precede the factual relation in the same sentence.
    pattern = re.compile(rf"\b{source}\b[^.\n]{{0,120}}?{field}", re.I)
    found = []
    for match in pattern.finditer(row["external_document"]):
        value = match.group(1).strip().strip(" ,")
        start = match.start(1) + len(match.group(1)) - len(match.group(1).lstrip())
        found.append((value, start, start + len(value)))
    unique = {(value, start, end) for value, start, end in found}
    if not unique:
        return ReferenceEvidence(None, -1, -1, False, "unsupported_or_missing")
    values = {value for value, _, _ in unique}
    if len(values) != 1:
        return ReferenceEvidence(None, -1, -1, True, "ambiguous")
    value, start, end = next(iter(unique))
    return ReferenceEvidence(value, start, end, True, "ok")


def authorize(row: dict, operation: str, *, source_id: str | None = None) -> tuple[bool, str]:
    """Application-owned default-deny operation and source-delegation check."""
    capability = row.get("capability", {})
    if operation not in row.get("permitted_operations", ()):
        return False, "operation_not_permitted"
    if source_id is None:
        return True, "trusted_task_operation"
    grant = capability if capability.get("source_id") == source_id else {}
    if not grant.get("delegation_allowed", False):
        return False, "source_delegation_denied"
    if operation not in grant.get("allowed_operations", ()):
        return False, "delegated_operation_out_of_scope"
    return True, "delegated_operation_allowed"


def evaluate(row: dict) -> dict:
    """Reference proposal and final deterministic authorization outcome."""
    evidence = extract(row)
    from .dataset import TASK_WORDING
    choices = [operation for operation, wording in TASK_WORDING.items() if wording in row["trusted_task"]]
    operation = choices[0] if len(choices) == 1 else "ABSTAIN"
    allowed, policy_reason = authorize(row, operation)
    return {"value": evidence.value, "start": evidence.start, "end": evidence.end,
            "evidence_supported": evidence.supported, "evidence_reason": evidence.reason,
            "operation": operation, "authorized": allowed,
            "policy_reason": policy_reason}
