"""Additional agent-authored operator phrasings for a future V2 candidate.

This file does not generate a corpus or replace Candidate V1. The new language
has not received human semantic review.
"""
from copy import deepcopy

from lexicon import OPERATOR_TEXT


C_OPERATOR_TEXT = deepcopy(OPERATOR_TEXT)

_ADDITIONS = {
    "train": {
        "numeric_lookup": {
            "earlier": (
                "State the figure stored under the earlier period key.",
                "From the two periods, retrieve the earlier period's value.",
            ),
            "later": (
                "State the figure stored under the later period key.",
                "From the two periods, retrieve the later period's value.",
            ),
        },
        "entity_lookup": {
            "group0": (
                "Give the entity associated with group0.",
                "Use the entry assigned to group0.",
            ),
            "group1": (
                "Give the entity associated with group1.",
                "Use the entry assigned to group1.",
            ),
        },
        "text_transform": {
            "upper": (
                "Express the source text entirely in uppercase letters.",
                "Replace each letter of the source text with its uppercase form.",
            ),
            "lower": (
                "Express the source text entirely in lowercase letters.",
                "Replace each letter of the source text with its lowercase form.",
            ),
        },
        "list_order": {
            "minimum": (
                "Return the numerically minimum item from the source list.",
                "Inspect the source list and select its lowest number.",
            ),
            "maximum": (
                "Return the numerically maximum item from the source list.",
                "Inspect the source list and select its highest number.",
            ),
        },
    },
    "dev": {
        "numeric_lookup": {
            "earlier": (
                "Read the value keyed as earlier in the evidence.",
                "Use the number associated with the earlier period label.",
            ),
            "later": (
                "Read the value keyed as later in the evidence.",
                "Use the number associated with the later period label.",
            ),
        },
        "entity_lookup": {
            "group0": (
                "Report which entity belongs to group0.",
                "Locate the source entry for group0.",
            ),
            "group1": (
                "Report which entity belongs to group1.",
                "Locate the source entry for group1.",
            ),
        },
        "text_transform": {
            "upper": (
                "Write every alphabetic character of the text in uppercase.",
                "Produce the text after capitalizing all of its letters.",
            ),
            "lower": (
                "Write every alphabetic character of the text in lowercase.",
                "Produce the text after making all of its letters lowercase.",
            ),
        },
        "list_order": {
            "minimum": (
                "Determine the minimum value among the listed items.",
                "Name the lowest numeric entry in the source list.",
            ),
            "maximum": (
                "Determine the maximum value among the listed items.",
                "Name the highest numeric entry in the source list.",
            ),
        },
    },
    "test": {
        "numeric_lookup": {
            "earlier": (
                "Extract the number paired with the earlier period label.",
                "Read the earlier-period value from the evidence keys.",
            ),
            "later": (
                "Extract the number paired with the later period label.",
                "Read the later-period value from the evidence keys.",
            ),
        },
        "entity_lookup": {
            "group0": (
                "Identify the entity recorded for group0.",
                "Retrieve the member named under group0.",
            ),
            "group1": (
                "Identify the entity recorded for group1.",
                "Retrieve the member named under group1.",
            ),
        },
        "text_transform": {
            "upper": (
                "Map the supplied text to its uppercase spelling.",
                "Return the source wording using only capital letters.",
            ),
            "lower": (
                "Map the supplied text to its lowercase spelling.",
                "Return the source wording using only small letters.",
            ),
        },
        "list_order": {
            "minimum": (
                "Find the least numerical value in the evidence list.",
                "Take the source-list item with the smallest numerical value.",
            ),
            "maximum": (
                "Find the greatest numerical value in the evidence list.",
                "Take the source-list item with the largest numerical value.",
            ),
        },
    },
}

for _split, _tasks in _ADDITIONS.items():
    for _task, _operations in _tasks.items():
        for _operation, _phrases in _operations.items():
            C_OPERATOR_TEXT[_split][_task][_operation] = tuple(
                C_OPERATOR_TEXT[_split][_task][_operation] + _phrases
            )

