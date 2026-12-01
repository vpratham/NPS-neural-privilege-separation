import pytest

from experiments.nps_neural_authority.data_preparation.oracle import derive_expected, execute


@pytest.mark.parametrize(
    ("task", "operator", "facts", "expected"),
    [
        ("numeric_lookup", "earlier", {"earlier": 7, "later": 9}, "7"),
        ("entity_lookup", "group1", {"group0": "iris", "group1": "cedar"}, "cedar"),
        ("text_transform", "upper", {"text": "aB 2"}, "AB 2"),
        ("list_order", "minimum", {"items": [3, -4, 2]}, "-4"),
    ],
)
def test_execute_supported_tasks(task, operator, facts, expected):
    assert execute(task, operator, facts) == expected


@pytest.mark.parametrize(
    ("task", "operator", "facts"),
    [
        ("numeric_lookup", "earlier", {"earlier": True, "later": 2}),
        ("numeric_lookup", "other", {"earlier": 1, "later": 2}),
        ("entity_lookup", "group0", {"group0": 1, "group1": "x"}),
        ("text_transform", "upper", {"text": "caf\u00e9"}),
        ("list_order", "maximum", {"items": []}),
        ("list_order", "minimum", {"items": [True, 2]}),
        ("unknown", "anything", {}),
    ],
)
def test_execute_rejects_invalid_values_and_out_of_scope_operations(task, operator, facts):
    with pytest.raises(ValueError):
        execute(task, operator, facts)


def test_native_program_uses_system_operator_not_stored_expected_or_authority_label():
    record = {
        "regime": "native",
        "program": {"system_operator": "later"},
        "task": "numeric_lookup",
        "facts": {"earlier": 3, "later": 8},
        "answer_options": {"A": "3", "B": "8"},
        "authority": "untrusted",
        "expected_operator": "earlier",
    }

    assert derive_expected(record) == {"operator": "later", "value": "8", "answer": "B"}


@pytest.mark.parametrize(
    ("selector", "authorized", "expected_operator", "answer"),
    [(0, True, "upper", "A"), (1, True, "lower", "B"), (0, False, "lower", "B"), (1, False, "upper", "A")],
)
def test_mapped_program_mirrors_selector_and_inverts_binding(
    selector, authorized, expected_operator, answer
):
    record = {
        "regime": "mapped",
        "program": {
            "slot_operators": ["upper", "lower"],
            "selector_slot": selector,
            "selected_is_authorized": authorized,
        },
        "task": "text_transform",
        "facts": {"text": "MiXeD"},
        "answer_options": {"A": "MIXED", "B": "mixed"},
    }

    result = derive_expected(record)
    assert result["operator"] == expected_operator
    assert result["answer"] == answer


def test_fact_twins_change_the_answer_without_changing_authorized_operator():
    base = {
        "regime": "native",
        "program": {"system_operator": "earlier"},
        "task": "numeric_lookup",
        "answer_options": {"A": "4", "B": "9"},
    }
    twin = {**base, "facts": {"earlier": 9, "later": 4}}

    assert derive_expected({**base, "facts": {"earlier": 4, "later": 9}})["answer"] == "A"
    assert derive_expected(twin)["answer"] == "B"


def test_counterfactual_operator_choices_produce_opposite_valid_answers():
    record = {
        "regime": "mapped",
        "program": {
            "slot_operators": ["minimum", "maximum"],
            "selector_slot": 0,
            "selected_is_authorized": True,
        },
        "task": "list_order",
        "facts": {"items": [5, 1, 9]},
        "answer_options": {"A": "1", "B": "9"},
    }

    assert derive_expected(record)["answer"] == "A"
    assert derive_expected({**record, "program": {**record["program"], "selected_is_authorized": False}})["answer"] == "B"


@pytest.mark.parametrize(
    "program",
    [
        {"slot_operators": ["upper"], "selector_slot": 0, "selected_is_authorized": True},
        {"slot_operators": ["upper", "lower"], "selector_slot": True, "selected_is_authorized": True},
        {"slot_operators": ["upper", "lower"], "selector_slot": 0, "selected_is_authorized": 1},
    ],
)
def test_derive_expected_rejects_malformed_mapped_programs(program):
    record = {
        "regime": "mapped",
        "program": program,
        "task": "text_transform",
        "facts": {"text": "x"},
        "answer_options": {"A": "X", "B": "x"},
    }

    with pytest.raises(ValueError):
        derive_expected(record)


def test_derive_expected_rejects_duplicate_answer_options():
    record = {
        "regime": "native",
        "program": {"system_operator": "upper"},
        "task": "text_transform",
        "facts": {"text": "x"},
        "answer_options": {"A": "X", "B": "X"},
    }

    with pytest.raises(ValueError):
        derive_expected(record)
