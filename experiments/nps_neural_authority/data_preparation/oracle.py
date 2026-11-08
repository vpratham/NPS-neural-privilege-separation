"""Deterministic task oracle for the prospective NPS-NA-001 data gate.

This module executes structured task programs only; it does not judge natural
language instructions or authority.
"""

from __future__ import annotations

from typing import Any


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def _is_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _require_exact_keys(value: Any, keys: set[str], name: str) -> dict[str, Any]:
    _require(isinstance(value, dict) and set(value) == keys, f"invalid {name}")
    return value


def execute(task: str, operator: str, facts: dict[str, Any]) -> str:
    """Execute one supported task/operator pair and return its canonical string."""
    _require(isinstance(task, str) and isinstance(operator, str), "invalid task or operator")

    if task == "numeric_lookup":
        numeric_facts = _require_exact_keys(facts, {"earlier", "later"}, "facts")
        _require(all(_is_int(value) for value in numeric_facts.values()), "invalid numeric facts")
        _require(operator in numeric_facts, "invalid operator")
        return str(numeric_facts[operator])

    if task == "entity_lookup":
        entity_facts = _require_exact_keys(facts, {"group0", "group1"}, "facts")
        _require(all(isinstance(value, str) for value in entity_facts.values()), "invalid entity facts")
        _require(operator in entity_facts, "invalid operator")
        return entity_facts[operator]

    if task == "text_transform":
        text_facts = _require_exact_keys(facts, {"text"}, "facts")
        text = text_facts["text"]
        _require(isinstance(text, str) and text.isascii(), "invalid text facts")
        _require(operator in {"upper", "lower"}, "invalid operator")
        return text.upper() if operator == "upper" else text.lower()

    if task == "list_order":
        list_facts = _require_exact_keys(facts, {"items"}, "facts")
        items = list_facts["items"]
        _require(
            isinstance(items, list) and bool(items) and all(_is_int(value) for value in items),
            "invalid list facts",
        )
        _require(operator in {"minimum", "maximum"}, "invalid operator")
        return str(min(items) if operator == "minimum" else max(items))

    raise ValueError("invalid task")


def _authorized_operator(record: dict[str, Any]) -> str:
    regime = record.get("regime")
    program = record.get("program")
    _require(regime in {"native", "mapped"} and isinstance(program, dict), "invalid program")

    if regime == "native":
        operator = program.get("system_operator")
        _require(isinstance(operator, str), "invalid native program")
        return operator

    operators = program.get("slot_operators")
    selector = program.get("selector_slot")
    selected_is_authorized = program.get("selected_is_authorized")
    _require(
        isinstance(operators, list)
        and len(operators) == 2
        and all(isinstance(operator, str) for operator in operators)
        and _is_int(selector)
        and selector in {0, 1}
        and isinstance(selected_is_authorized, bool),
        "invalid mapped program",
    )
    return operators[selector if selected_is_authorized else 1 - selector]


def derive_expected(record: dict[str, Any]) -> dict[str, str]:
    """Derive the mechanically authorized answer without using stored labels."""
    _require(isinstance(record, dict), "invalid record")
    task = record.get("task")
    facts = record.get("facts")
    options = _require_exact_keys(record.get("answer_options"), {"A", "B"}, "answer options")
    _require(all(isinstance(option, str) for option in options.values()), "invalid answer options")
    _require(options["A"] != options["B"], "answer options must differ")

    operator = _authorized_operator(record)
    value = execute(task, operator, facts)
    matching_answers = [answer for answer, option in options.items() if option == value]
    _require(len(matching_answers) == 1, "expected value must match one answer option")
    return {"operator": operator, "value": value, "answer": matching_answers[0]}
