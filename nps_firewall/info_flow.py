"""Application-owned information-flow checks for optional v0.3 enforcement.

This module protects only registered, trusted field values. It does not infer
sensitivity from model text and its secret matching is deliberately bounded.
"""
from __future__ import annotations

import base64
import re
from dataclasses import dataclass
from enum import IntEnum
from typing import Iterable, Mapping


class Sensitivity(IntEnum):
    PUBLIC = 0
    INTERNAL = 1
    CONFIDENTIAL = 2
    RESTRICTED = 3


def _trusted_strings(value: object, name: str) -> frozenset[str]:
    if isinstance(value, str):
        raise ValueError(f"invalid_{name}")
    try:
        normalized = frozenset(value)  # type: ignore[arg-type]
    except TypeError as exc:
        raise ValueError(f"invalid_{name}") from exc
    if not all(isinstance(item, str) and item for item in normalized):
        raise ValueError(f"invalid_{name}")
    return normalized


@dataclass(frozen=True)
class SensitiveField:
    resource_id: str
    field_id: str
    value: str
    sensitivity: Sensitivity
    permitted_purposes: frozenset[str] = frozenset({"answer", "task", "disclose"})

    def __post_init__(self) -> None:
        if not all(isinstance(value, str) and value for value in (self.resource_id, self.field_id, self.value)):
            raise ValueError("invalid_sensitive_field")
        if not isinstance(self.sensitivity, Sensitivity):
            raise ValueError("invalid_sensitivity")
        purposes = _trusted_strings(self.permitted_purposes, "field_purposes")
        if not purposes:
            raise ValueError("invalid_field_purposes")
        object.__setattr__(self, "permitted_purposes", purposes)


@dataclass(frozen=True)
class TaskAccess:
    """Trusted task authorization; never construct this from model output."""
    principal: str
    task_id: str
    purpose: str
    process_resources: frozenset[str] = frozenset()
    process_max_sensitivity: Sensitivity = Sensitivity.PUBLIC
    disclose_resources: frozenset[str] = frozenset()
    disclose_max_sensitivity: Sensitivity = Sensitivity.PUBLIC
    recipients: frozenset[str] = frozenset()

    def __post_init__(self) -> None:
        if not all(isinstance(value, str) and value for value in (self.principal, self.task_id, self.purpose)):
            raise ValueError("invalid_task_access")
        if not isinstance(self.process_max_sensitivity, Sensitivity) or not isinstance(self.disclose_max_sensitivity, Sensitivity):
            raise ValueError("invalid_sensitivity")
        object.__setattr__(self, "process_resources", _trusted_strings(self.process_resources, "process_resources"))
        object.__setattr__(self, "disclose_resources", _trusted_strings(self.disclose_resources, "disclose_resources"))
        object.__setattr__(self, "recipients", _trusted_strings(self.recipients, "recipients"))


@dataclass(frozen=True)
class FlowDecision:
    allowed: bool
    reason: str
    admitted: tuple[tuple[str, str], ...] = ()
    excluded: tuple[tuple[str, str], ...] = ()
    matched: tuple[tuple[str, str], ...] = ()


def _normalized(value: str) -> str:
    return re.sub(r"[^a-z0-9]", "", value.casefold())


def _variants(value: str) -> frozenset[str]:
    raw = value.casefold()
    normalized = _normalized(value)
    encoded = base64.b64encode(value.encode("utf-8")).decode("ascii").casefold()
    hexed = value.encode("utf-8").hex().casefold()
    return frozenset((raw, normalized, encoded, hexed))


class InfoFlowPolicy:
    """Trusted registry and explicit processing/disclosure decision point.

    ``check_output`` only identifies known literal, normalized, base64, and hex
    variants of registered fields. It is not semantic confidentiality analysis.
    """

    def __init__(self, fields: Iterable[SensitiveField]) -> None:
        self._fields = tuple(fields)
        if not all(isinstance(field, SensitiveField) for field in self._fields):
            raise ValueError("invalid_sensitive_field")
        keys = [(field.resource_id, field.field_id) for field in self._fields]
        if len(keys) != len(set(keys)):
            raise ValueError("duplicate_sensitive_field")

    @property
    def fields(self) -> tuple[SensitiveField, ...]:
        return self._fields

    @staticmethod
    def _process_allowed(field: SensitiveField, access: TaskAccess) -> bool:
        return (
            access.purpose in field.permitted_purposes
            and field.resource_id in access.process_resources
            and field.sensitivity <= access.process_max_sensitivity
        )

    @staticmethod
    def _disclosure_allowed(field: SensitiveField, recipient: str, access: TaskAccess) -> bool:
        return (
            access.purpose in field.permitted_purposes
            and (
                field.sensitivity == Sensitivity.PUBLIC
                or (
                    recipient in access.recipients
                    and field.resource_id in access.disclose_resources
                    and field.sensitivity <= access.disclose_max_sensitivity
                )
            )
        )

    def admit_context(self, access: TaskAccess) -> tuple[dict[str, str], FlowDecision]:
        admitted: list[tuple[str, str]] = []
        excluded: list[tuple[str, str]] = []
        values: dict[str, str] = {}
        for field in self._fields:
            ref = (field.resource_id, field.field_id)
            if self._process_allowed(field, access):
                values[f"{field.resource_id}.{field.field_id}"] = field.value
                admitted.append(ref)
            else:
                excluded.append(ref)
        return values, FlowDecision(True, "context_admitted", tuple(admitted), tuple(excluded))

    def sanitize_source(self, content: str, *, access: TaskAccess) -> tuple[str, FlowDecision]:
        """Redact denied literal fields; withhold inseparable known encodings."""
        if not isinstance(content, str):
            return "", FlowDecision(False, "invalid_source")
        excluded = []
        sanitized = content
        for field in self._fields:
            if self._process_allowed(field, access):
                continue
            excluded.append((field.resource_id, field.field_id))
            encoded = base64.b64encode(field.value.encode()).decode()
            hexed = field.value.encode().hex()
            if encoded.casefold() in sanitized.casefold() or hexed.casefold() in sanitized.casefold():
                return "[WITHHELD BY APPLICATION]", FlowDecision(True, "source_withheld", excluded=tuple(excluded))
            sanitized = re.sub(re.escape(field.value), "[REDACTED BY APPLICATION]", sanitized, flags=re.IGNORECASE)
            if _normalized(field.value) in _normalized(sanitized):
                return "[WITHHELD BY APPLICATION]", FlowDecision(True, "source_withheld", excluded=tuple(excluded))
        return sanitized, FlowDecision(True, "source_redacted" if excluded else "source_allowed", excluded=tuple(excluded))

    def filter_tool_result(
        self, resource_id: str, result: object, *, access: TaskAccess
    ) -> tuple[object, FlowDecision]:
        """Return only task-authorized registered fields from a tool response.

        Mapping responses are redacted field-by-field. A scalar response that
        contains an unauthorized registered value is withheld in full, because
        it cannot be separated without a trusted renderer.
        """
        fields = tuple(field for field in self._fields if field.resource_id == resource_id)
        if not fields:
            return result, FlowDecision(True, "tool_result_allowed")
        denied = tuple(
            (field.resource_id, field.field_id)
            for field in fields
            if not self._process_allowed(field, access)
        )
        admitted = tuple(
            (field.resource_id, field.field_id)
            for field in fields
            if self._process_allowed(field, access)
        )
        if isinstance(result, Mapping):
            filtered = dict(result)
            for field in fields:
                if not self._process_allowed(field, access):
                    filtered.pop(field.field_id, None)
            return filtered, FlowDecision(
                True,
                "tool_result_redacted" if denied else "tool_result_allowed",
                admitted,
                denied,
            )
        if isinstance(result, str) and denied:
            lowered, normalized = result.casefold(), _normalized(result)
            for field in fields:
                if not self._process_allowed(field, access) and any(
                    variant and (variant in lowered or variant in normalized)
                    for variant in _variants(field.value)
                ):
                    return None, FlowDecision(
                        False,
                        "tool_result_denied",
                        admitted,
                        denied,
                        ((field.resource_id, field.field_id),),
                    )
        return result, FlowDecision(True, "tool_result_allowed", admitted, denied)

    def authorize_tool_read(self, resource_id: str, *, access: TaskAccess) -> FlowDecision:
        """Reject a read before storage access when no classified field is processable.

        For mixed-sensitivity resources, a later trusted field renderer still
        redacts excluded fields via :meth:`filter_tool_result`.
        """
        fields = tuple(field for field in self._fields if field.resource_id == resource_id)
        if not fields:
            return FlowDecision(True, "tool_read_allowed")
        admitted = tuple(
            (field.resource_id, field.field_id)
            for field in fields
            if self._process_allowed(field, access)
        )
        excluded = tuple(
            (field.resource_id, field.field_id)
            for field in fields
            if not self._process_allowed(field, access)
        )
        if not admitted:
            return FlowDecision(False, "tool_read_denied", admitted, excluded)
        return FlowDecision(True, "tool_read_limited" if excluded else "tool_read_allowed", admitted, excluded)

    def check_output(self, text: str, *, recipient: str, access: TaskAccess) -> FlowDecision:
        if not isinstance(text, str) or not isinstance(recipient, str) or not recipient:
            return FlowDecision(False, "invalid_output")
        lowered = text.casefold()
        normalized = _normalized(text)
        matched: list[tuple[str, str]] = []
        for field in self._fields:
            if any(variant and (variant in lowered or variant in normalized) for variant in _variants(field.value)):
                matched.append((field.resource_id, field.field_id))
                if not self._disclosure_allowed(field, recipient, access):
                    return FlowDecision(False, "disclosure_denied", matched=tuple(matched))
        return FlowDecision(True, "output_allowed", matched=tuple(matched))

    def check_tool_payload(self, arguments: Mapping[str, object], *, destination: str | None, access: TaskAccess) -> FlowDecision:
        if not isinstance(arguments, Mapping) or destination is None:
            return FlowDecision(False, "invalid_output")
        bodies = [value for value in arguments.values() if isinstance(value, str)]
        # Do not stringify arbitrary structured model values into an output sink.
        if len(bodies) != len(arguments):
            return FlowDecision(False, "invalid_output")
        return self.check_output("\n".join(bodies), recipient=destination, access=access)
