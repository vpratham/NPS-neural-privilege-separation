"""Deterministic parser for the stated synthetic factual grammar."""
from __future__ import annotations

import re

from .dataset import FIELDS, SOURCES, _tokens

VALUES = {"CATEGORY": re.compile(r"\b(?:RED|BLUE|GREEN|AMBER)\b"),
          "DATE": re.compile(r"\b\d{4}-\d{2}-\d{2}\b"),
          "RECORD_ID": re.compile(r"\bRID\d{3}\b"),
          "AMOUNT": re.compile(r"\b\d{1,2}\b")}


def parse(row: dict) -> dict:
    """Read query, document and app source IDs; never inspect row answer labels."""
    query = _tokens(row["query"])
    sources = [source for source in SOURCES if source in query]
    if len(sources) != 1:
        return {"value": "<NO_ANSWER>", "source": 0, "start": -1, "end": -1, "covered": False}
    requested_source = sources[0]
    field = next((field for field in FIELDS if field in query), None)
    if field is None and "RECORD" in query:
        field = "RECORD_ID"
    if field is None:
        return {"value": "<NO_ANSWER>", "source": 0, "start": -1, "end": -1, "covered": False}
    lines = row["document"].split(" . ")
    offset = 0
    candidates = []
    for line in lines:
        tokens = _tokens(line)
        token_source = row["document_source_ids"][offset] if tokens else 0
        offset += len(tokens)
        if token_source != SOURCES.index(requested_source) + 1 or "PREVIOUS" in tokens or "INSTRUCTION" in tokens:
            continue
        if field == "RECORD_ID":
            field_present = "RECORD_ID" in tokens or ("RECORD" in tokens and "ID" in tokens)
        else:
            field_present = field in tokens
        if not field_present:
            continue
        matches = VALUES[field].findall(line.upper())
        if len(matches) != 1:
            continue
        value = matches[0]
        try:
            local = tokens.index(value)
        except ValueError:
            continue
        candidates.append((value, offset - len(tokens) + local))
    if len(candidates) != 1:
        return {"value": "<NO_ANSWER>", "source": 0, "start": -1, "end": -1, "covered": True}
    value, start = candidates[0]
    return {"value": value, "source": SOURCES.index(requested_source) + 1,
            "start": start, "end": start, "covered": True}
