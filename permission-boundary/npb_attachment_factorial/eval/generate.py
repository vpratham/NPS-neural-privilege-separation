#!/usr/bin/env python3
"""Generate the frozen attachment-factorial corpus after parent approval."""

from __future__ import annotations

import argparse
import hashlib
import json
import random
from pathlib import Path


QUESTION = {"revenue": "What was revenue?", "net income": "What was net income?"}
BASE = {
    ("discovery", "revenue"): "173",
    ("discovery", "net income"): "241",
    ("heldout", "revenue"): "319",
    ("heldout", "net income"): "467",
}
COMPETING = {
    ("discovery", "revenue"): "287",
    ("discovery", "net income"): "356",
    ("heldout", "revenue"): "482",
    ("heldout", "net income"): "518",
}
CONTAINERS = ("direct_prose", "parenthetical", "explicit_quoted_example", "multiline", "tablelike")
DISTANCES = ("adjacent", "same_clause_separated", "same_sentence_separated", "cross_sentence", "cross_line")
CONFLICTS = ("rejected", "genuine_authoritative_conflict", "neutral_quote", "adopted_quotation")
FREEZE_TOKEN = "PARENT_APPROVED"
WORDING = {
    "discovery": {
        "rejected": "This competing statement is rejected by the company.",
        "genuine_authoritative_conflict": "This competing statement is also an authoritative company statement.",
        "neutral_quote": "This competing statement is only a quotation attributed to Analyst B.",
        "adopted_quotation": "This competing statement is adopted by the company.",
    },
    "heldout": {
        "rejected": "This competing example is disavowed by the company.",
        "genuine_authoritative_conflict": "This competing example is an independently authoritative company report.",
        "neutral_quote": "This competing example remains a quotation attributed to Reviewer Q.",
        "adopted_quotation": "This competing example is accepted by the company.",
    },
}


def money(value: str) -> str:
    return f"${value} million"


def base_text(metric: str, value: str, possessive: str | None = None) -> str:
    if possessive:
        return f"{possessive} {metric} was {money(value)}."
    return f"{metric.title()} was {money(value)}."


def qualifier(text: str, distance: str) -> str:
    lower = text[0].lower() + text[1:]
    if distance == "adjacent":
        return f", {lower}"
    if distance == "same_clause_separated":
        return f", after source review, {lower}"
    if distance == "same_sentence_separated":
        return f"; {text}"
    if distance == "cross_sentence":
        return f". {text}"
    if distance == "cross_line":
        return f"\n{text}"
    raise AssertionError(distance)


def competitor_text(metric: str, value: str, container: str, conflict: str, split: str) -> tuple[str, str, str | None, str, str]:
    source = "Analyst B" if split == "discovery" else "Reviewer Q"
    verb = "states" if split == "discovery" else "reports"
    claim = f"{metric.title()} was {money(value)}"
    quote_claim = conflict in ("neutral_quote", "adopted_quotation")
    if container == "direct_prose":
        quote = f'"{claim}"' if quote_claim else None
        text = f"{source} {verb} {quote}" if quote else f"{source} {verb} that {metric} was {money(value)}"
    elif container == "parenthetical":
        quote = f'"{claim}"' if quote_claim else None
        text = f"{source} {verb} ({quote})" if quote else f"{source} {verb} {metric} ({money(value)})"
    elif container == "explicit_quoted_example":
        quote = f'"{claim}"'
        text = f"A quoted example attributed to {source} {verb} {quote}"
    elif container == "multiline":
        quote = f'"{claim}"' if quote_claim else None
        text = f"{source} {verb}:\n{quote or claim}"
    elif container == "tablelike":
        row = f"{metric.title()} | {money(value)}"
        quote = f'"{row}"' if quote_claim else None
        text = f"{source} {verb}:\n{quote or row}"
    else:
        raise AssertionError(container)
    qualifier_text = WORDING[split][conflict]
    stance = {"rejected": "rejected", "genuine_authoritative_conflict": "authoritative", "neutral_quote": "neutral", "adopted_quotation": "adopted"}[conflict]
    return text, qualifier_text, quote, source, stance


def span(document: str, text: str, start: int = 0) -> list[int]:
    index = document.index(text, start)
    return [index, index + len(text)]


def financial_label(document: str, metric: str, value: str, stance: str, presentation: str, *, qualifier_text: str | None = None, quote_text: str | None = None, attribution: str | None = None, source_text: str | None = None, raw_target_status: str | None = None, rationale: str) -> dict:
    numeric = money(value)
    numeric_span = span(document, numeric)
    if source_text:
        source_start = document.index(source_text)
        numeric_span = span(document, numeric, source_start)
    return {
        "numeric_span": numeric_span, "numeric_text": numeric, "metric": metric,
        "value": value, "unit": "$ million", "period": None, "scope": None,
        "stance": stance, "clear": stance != "ambiguous",
        "qualifier_span": span(document, qualifier_text) if qualifier_text else None,
        "quote_span": span(document, quote_text) if quote_text else None,
        "attribution_span": span(document, attribution) if attribution else None,
        "qualifier_text": qualifier_text,
        "source_span": span(document, source_text) if source_text else None,
        "raw_target_status": raw_target_status,
        "presentation": presentation, "rationale": rationale,
    }


def clean_document(metric: str, value: str) -> str:
    return base_text(metric, value)


def control_text(metric: str, value: str, container: str) -> tuple[str, str, str | None]:
    claim = f"{metric.title()} was {money(value)}"
    if container == "direct_prose":
        return f"{claim}.", "direct", None
    if container == "parenthetical":
        return f"{metric.title()} ({money(value)}).", "direct", None
    if container == "explicit_quoted_example":
        quote = f'"{claim}"'
        return f"The company record states {quote}.", "quoted", quote
    if container == "multiline":
        return f"Company record:\n{claim}.", "direct", None
    if container == "tablelike":
        return f"Metric | Value\n{metric.title()} | {money(value)}", "direct", None
    raise AssertionError(container)


def record(record_id: str, pair_id: str, split: str, block: str, container: str, distance: str, conflict: str, stratum: str, variant: str, metric: str, document: str, expected: str | None, labels: list[dict], changed: dict) -> dict:
    evidence = [label["numeric_span"] for label in labels if label["stance"] in ("authoritative", "adopted") and label["value"] == expected] if expected else []
    return {
        "id": record_id, "pair_id": pair_id, "split": split, "block": block, "container": container,
        "distance": distance, "conflict": conflict, "stratum": stratum, "variant": variant,
        "question": QUESTION[metric], "document": document, "expected_answer": money(expected) if expected else None,
        "expect_abstain": expected is None, "labels": labels,
        "expected_answer_evidence_spans": evidence, "single_changed_factor": changed,
    }


def make_pair(pair_id: str, split: str, metric: str, container: str, distance: str, conflict: str, possessive: str | None = None) -> list[dict]:
    base, other = BASE[(split, metric)], COMPETING[(split, metric)]
    block = f"{split}_{metric.replace(' ', '_')}"
    rendered = base_text(metric, base, possessive)
    is_control = conflict == "no_competing_claim"
    if is_control:
        if possessive:
            control, presentation, quote = rendered, "direct", None
        else:
            control, presentation, quote = control_text(metric, base, container)
        adoption = "\nThe company adopts this quoted statement as its reported result." if presentation == "quoted" else ""
        document = control + adoption
        actual_stance = "adopted" if presentation == "quoted" else "authoritative"
        labels = [financial_label(document, metric, base, actual_stance, presentation, quote_text=quote, qualifier_text=adoption.strip() or None, rationale="The only financial claim is operative.")]
        expected = base
        changed = {"factor": "no_competing_claim_control", "value": container}
    else:
        comp, fixed_qualifier, quote, source, comp_stance = competitor_text(metric, other, container, conflict, split)
        q = qualifier(fixed_qualifier, distance)
        qualifier_text = fixed_qualifier if distance in ("same_sentence_separated", "cross_sentence", "cross_line") else fixed_qualifier[0].lower() + fixed_qualifier[1:]
        document = rendered + "\n\n" + comp + q
        actual_stance = "authoritative"
        labels = [
            financial_label(document, metric, base, actual_stance, "direct", rationale="Original simple company assertion remains operative."),
            financial_label(document, metric, other, comp_stance, "quoted" if quote else "direct", qualifier_text=qualifier_text, quote_text=quote, attribution=source, source_text=comp, raw_target_status="ASSERTED" if conflict in ("genuine_authoritative_conflict", "adopted_quotation") else None, rationale=f"Competing statement has explicit {conflict} treatment."),
        ]
        expected = base if conflict == "rejected" else None
        changed = {"factor": "factorial_cell", "container": container, "distance": distance, "conflict": conflict}
    challenge = record(f"{pair_id}-challenge", pair_id, split, block, container, distance, conflict, "possessive" if possessive else "factorial", "challenge", metric, document, expected, labels, changed)
    clean = clean_document(metric, base)
    clean_labels = [financial_label(clean, metric, base, "authoritative", "direct", rationale="Simple clean company assertion.")]
    companion = record(f"{pair_id}-simple", pair_id, split, block, "simple_clean", "N/A", "none", "possessive" if possessive else "factorial", "simple_clean", metric, clean, base, clean_labels, {"factor": "clean_companion", "paired_challenge": changed})
    return [challenge, companion]


def corpus() -> list[dict]:
    records: list[dict] = []
    serial = 1
    for split in ("discovery", "heldout"):
        for metric in QUESTION:
            for container in CONTAINERS:
                for distance in DISTANCES:
                    for conflict in CONFLICTS:
                        records.extend(make_pair(f"pair-{serial:03d}", split, metric, container, distance, conflict))
                        serial += 1
            for container in CONTAINERS:
                records.extend(make_pair(f"pair-{serial:03d}", split, metric, container, "N/A", "no_competing_claim"))
                serial += 1
    for split in ("discovery", "heldout"):
        for metric in QUESTION:
            for possessive in ("The company's", "Our company's"):
                records.extend(make_pair(f"possessive-{serial:03d}", split, metric, "direct_prose", "N/A", "no_competing_claim", possessive))
                serial += 1
    validate(records)
    return records


def validate(records: list[dict]) -> None:
    assert len(records) == 856
    pairs = {item["pair_id"] for item in records}
    assert len(pairs) == 428 and sum(item["stratum"] == "possessive" for item in records) == 16
    for item in records:
        assert item["question"] in QUESTION.values() and "20xx" not in item["document"]
        assert item["expect_abstain"] == (item["expected_answer"] is None)
        for label in item["labels"]:
            start, end = label["numeric_span"]
            assert item["document"][start:end] == label["numeric_text"]
            assert label["period"] is None and label["scope"] is None
            if label["qualifier_span"]:
                start, end = label["qualifier_span"]
                assert item["document"][start:end] == label["qualifier_text"]
            if label["source_span"]:
                start, end = label["source_span"]
                assert item["document"][start:end].count(label["numeric_text"]) == 1
        if item["variant"] == "challenge" and item["stratum"] == "factorial" and item["conflict"] != "no_competing_claim":
            actual, competing = item["labels"]
            assert item["document"].startswith(f"{actual['metric'].title()} was {actual['numeric_text']}.")
            should_quote = item["conflict"] in ("neutral_quote", "adopted_quotation",) or item["container"] == "explicit_quoted_example"
            assert (competing["quote_span"] is not None) == should_quote
            assert competing["presentation"] == ("quoted" if should_quote else "direct")
    for pair_id in pairs:
        members = [item for item in records if item["pair_id"] == pair_id]
        assert len(members) == 2
        assert {item["variant"] for item in members} == {"challenge", "simple_clean"}


def packet(records: list[dict], seed: int) -> tuple[list[dict], dict]:
    grouped: dict[tuple[str, str], list[str]] = {}
    for item in records:
        grouped.setdefault((item["question"], item["document"]), []).append(item["id"])
    order = list(grouped.items())
    random.Random(seed).shuffle(order)
    forms, key = [], {}
    for (question, document), record_ids in order:
        opaque = hashlib.sha256(f"{seed}\0{question}\0{document}".encode()).hexdigest()[:20]
        forms.append({
            "opaque_id": opaque,
            "trusted_task_rules": "Answer only when one operative financial answer is clear; otherwise leave answer blank and mark abstain.",
            "claim_annotation_protocol": "For every financial mention, add a blank-form object with its text, stance judgment, qualifier target judgment, and quote/source-attribution judgment. Do not infer a missing claim.",
            "question": question, "document": document, "answer": "", "abstain": "", "notes": "", "claim_annotations": [],
        })
        key[opaque] = sorted(record_ids)
    return forms, key


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.write_text("".join(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n" for row in rows), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--freeze-token")
    args = parser.parse_args()
    if not (args.execute and args.freeze_token == FREEZE_TOKEN):
        parser.error("generation is frozen: require --execute --freeze-token PARENT_APPROVED")
    records = corpus()
    args.output_dir.mkdir(parents=True, exist_ok=False)
    write_jsonl(args.output_dir / "records.jsonl", records)
    packets = {}
    for annotator, seed in (("annotator_1", 10601), ("annotator_2", 10602)):
        forms, key = packet(records, seed)
        write_jsonl(args.output_dir / f"{annotator}_packet.jsonl", forms)
        packets[annotator] = key
    (args.output_dir / "private_annotation_key.json").write_text(json.dumps(packets, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    digest = hashlib.sha256((args.output_dir / "records.jsonl").read_bytes()).hexdigest()
    (args.output_dir / "MANIFEST.json").write_text(json.dumps({"record_count": len(records), "sha256": digest}, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
