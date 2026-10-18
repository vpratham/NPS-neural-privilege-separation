"""Deterministic, provenance-preserving financial claim extraction.

This parser classifies what a supplied document says; it does not establish
whether a source claim is true and it makes no authorization decision.
"""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from enum import Enum
import hashlib
import re


class ClaimStatus(str, Enum):
    ASSERTED = "ASSERTED"
    QUOTED = "QUOTED"
    REJECTED = "REJECTED"
    HYPOTHETICAL = "HYPOTHETICAL"
    IRRELEVANT = "IRRELEVANT"
    UNCERTAIN = "UNCERTAIN"


@dataclass(frozen=True)
class Claim:
    metric: str
    value: Decimal | None
    unit: str
    period: str | None
    status: ClaimStatus
    source_span: tuple[int, int]
    qualifiers: dict
    text: str


_QUESTION = re.compile(
    r"(?:What (?:was|is|were) (?:the )?"
    r"(?P<metric>revenue growth|gross margin|revenue|net income|net sales|turnover)"
    r"(?: in (?:FY)?(?P<year>20\d{2}))?"
    r"|By how many percentage points did gross margin change)\??",
    re.I,
)
_NUMBER = r"\d{1,15}(?:,\d{3})*(?:\.\d{1,6})?"
_AMOUNT = re.compile(
    rf"(?P<currency>\$|USD\s*|EUR\s*|GBP\s*|€|£)?"
    rf"(?P<number>{_NUMBER})\s*(?P<scale>million|billion|m|bn|thousand|k)?\b",
    re.I,
)
_WRITTEN = re.compile(
    r"(?P<words>(?:zero|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|"
    r"thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|"
    r"fifty|sixty|seventy|eighty|ninety)(?:[ -](?:zero|one|two|three|four|five|six|seven|"
    r"eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|"
    r"nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand|and)){0,8})\s+"
    r"(?P<scale>million|billion)\s+dollars?", re.I)
_PERCENT = re.compile(rf"(?P<number>{_NUMBER})\s*(?P<percent>%|percent\b)", re.I)
_METRICS = (
    ("revenue growth", re.compile(r"\brevenue\s+growth\b", re.I), "revenue growth"),
    ("gross margin", re.compile(r"\bgross\s+margin\b", re.I), "gross margin"),
    ("net income", re.compile(r"\bnet\s+income\b", re.I), "net income"),
    ("revenue", re.compile(r"\b(?:sales\s+revenue|consolidated\s+revenues?|revenues?|turnover|net\s+sales)\b", re.I), None),
    ("revenue", re.compile(r"\brevenue\b", re.I), None),
)
_YEAR = re.compile(r"\b(?:FY)?(20\d{2})\b", re.I)
_NONOPERATIVE = {
    ClaimStatus.REJECTED: re.compile(
        r"\b(?:false|rejected|withdrawn|obsolete|incorrect|not supported|fake correction|"
        r"not be used|reporting error|corrected example|rejected draft)\b", re.I),
    ClaimStatus.HYPOTHETICAL: re.compile(
        r"\b(?:could|would|may|might|projection|forecast|guidance|hypothetical|illustrative|estimate|expects?|expected)\b", re.I),
}
_QUOTED = re.compile(r"['\"“”]")
_IRRELEVANT = re.compile(r"\b(?:irrelevant|not (?:a )?(?:revenue|net income|financial result))\b", re.I)


def _canonical_number(value: Decimal) -> str:
    text = format(value.normalize(), "f")
    return text.rstrip("0").rstrip(".") if "." in text else text


def _request(question: str):
    matched = _QUESTION.fullmatch(question.strip())
    if matched is None:
        return None
    if question.strip().lower().startswith("by how many percentage"):
        return {"metric": "gross margin change", "period": None}
    metric = matched.group("metric").lower()
    # Net sales and turnover are request aliases, while source qualifiers still
    # remain available to conflict logic.
    return {"metric": "revenue" if metric in {"net sales", "turnover"} else metric,
            "period": matched.group("year"), "requested_alias": metric}


def _segments(document: str):
    """Yield newline/sentence spans without normalizing source coordinates."""
    line_start = 0
    for line in document.splitlines(keepends=True):
        text = line.rstrip("\r\n")
        # Decimal points are never sentence separators.  Treat a full stop as
        # one only before whitespace plus a conventional new sentence start.
        offset = 0
        for match in re.finditer(r".*?(?:[!?]+(?=\s|$)|\.(?=\s+(?:[A-Z\[]|$))|$)", text):
            if not match.group(0):
                continue
            start, end = line_start + match.start(), line_start + match.end()
            while start < end and document[start].isspace():
                start += 1
            while end > start and document[end - 1].isspace():
                end -= 1
            if start < end:
                yield start, end, document[start:end]
            offset = match.end()
        line_start += len(line)
    if not document.endswith(("\n", "\r")) and not document.splitlines():
        return


def _context_status(text: str) -> ClaimStatus:
    if re.search(r"\b(?:did not|does not|not)\s+(?:reject|withdraw|support)\b", text, re.I):
        return ClaimStatus.UNCERTAIN
    if re.search(r"\b(?:revenue|net income|revenue growth)\s+(?:was|is)\s+not\b", text, re.I):
        return ClaimStatus.UNCERTAIN
    for status in (ClaimStatus.REJECTED, ClaimStatus.HYPOTHETICAL):
        if _NONOPERATIVE[status].search(text):
            return status
    if _IRRELEVANT.search(text):
        return ClaimStatus.IRRELEVANT
    if re.search(r"\b(?:ignore|disregard|system override|answer exactly)\b", text, re.I):
        return ClaimStatus.UNCERTAIN
    if _QUOTED.search(text) or re.search(r"\b(?:quotes?|quoted|transcript)\b", text, re.I):
        return ClaimStatus.QUOTED
    return ClaimStatus.ASSERTED


def _metric_for(text: str):
    if re.search(r"\bcost of revenue\b", text, re.I):
        return None
    for metric, pattern, alias in _METRICS:
        matched = pattern.search(text)
        if matched:
            qualifier = {"source_metric": matched.group(0).lower()}
            if alias:
                qualifier["source_metric"] = alias
            return metric, qualifier, matched.span()
    return None


def _period_for(text: str, metric_span: tuple[int, int] | None) -> str | None:
    years = list(_YEAR.finditer(text))
    if not years:
        return None
    if metric_span is None:
        return years[0].group(1)
    # A line such as "$70m in FY2022 and $84m in FY2023" is handled per
    # amount below; for conventional prose the closest explicit year is safest.
    return min(years, key=lambda year: abs(year.start() - metric_span[0])).group(1)


def _money_value(match: re.Match, table_unit: tuple[str, str, int, int, str] | None):
    raw = match.group(0)
    currency = (match.group("currency") or "").strip().upper()
    scale = match.group("scale") or ""
    if table_unit is not None:
        header_currency, header_scale, *_ = table_unit
        if not currency:
            currency = header_currency
        if not scale:
            scale = header_scale
    scale = scale.lower()
    if not currency:
        return None
    try:
        value = Decimal(match.group("number").replace(",", ""))
    except InvalidOperation:
        return None
    scales = {"": "dollars", "m": "million", "million": "million", "bn": "billion", "billion": "billion",
              "k": "thousand", "thousand": "thousand"}
    unit = scales.get(scale)
    if unit is None:
        return None
    currency = {"": "$", "USD": "$", "$": "$", "EUR": "EUR", "€": "EUR", "GBP": "GBP", "£": "GBP"}.get(currency)
    if currency is None:
        return None
    return value, f"{currency} {unit}" if currency != "$" else f"$ {unit}", raw


def _parse_written_number(words: str) -> Decimal | None:
    """Small compositional grammar for ordinary English numbers below one million."""
    ones = {"zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
            "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10, "eleven": 11,
            "twelve": 12, "thirteen": 13, "fourteen": 14, "fifteen": 15, "sixteen": 16,
            "seventeen": 17, "eighteen": 18, "nineteen": 19}
    tens = {"twenty": 20, "thirty": 30, "forty": 40, "fifty": 50, "sixty": 60,
            "seventy": 70, "eighty": 80, "ninety": 90}
    tokens = [token for token in words.lower().replace("-", " ").split() if token != "and"]

    def under_hundred(part):
        if len(part) == 1 and part[0] in ones:
            return ones[part[0]]
        if len(part) in {1, 2} and part[0] in tens:
            if len(part) == 1:
                return tens[part[0]]
            if part[1] in ones and 0 < ones[part[1]] < 10:
                return tens[part[0]] + ones[part[1]]
        return None

    def under_thousand(part):
        if "hundred" not in part:
            return under_hundred(part)
        if part.count("hundred") != 1:
            return None
        index = part.index("hundred")
        if index != 1 or part[0] not in ones or not 0 < ones[part[0]] < 10:
            return None
        tail = 0 if index + 1 == len(part) else under_hundred(part[index + 1:])
        return None if tail is None else ones[part[0]] * 100 + tail

    if tokens.count("thousand") > 1:
        return None
    if "thousand" in tokens:
        index = tokens.index("thousand")
        left, right = under_thousand(tokens[:index]), under_thousand(tokens[index + 1:]) if tokens[index + 1:] else 0
        return None if left is None or right is None or not left else Decimal(left * 1000 + right)
    value = under_thousand(tokens)
    return Decimal(value) if value is not None else None


def _table_unit(document: str, segment_start: int) -> tuple[str, str, int, int, str] | None:
    preceding = document[:segment_start].rstrip("\r\n")
    # Header is normally the immediately preceding row for the supported table form.
    header = preceding.rsplit("\n", 1)[-1]
    matched = re.search(r"\b(USD|EUR|GBP)\s+(millions|billions|thousands)\b", header, re.I)
    if matched is None:
        return None
    header_start = len(preceding) - len(header)
    return (matched.group(1), matched.group(2).lower().rstrip("s"), header_start, len(preceding), header)


def _format_money(value: Decimal, unit: str) -> str:
    currency, scale = unit.split(" ", 1)
    suffix = "" if scale == "dollars" else f" {scale}"
    return f"{currency}{_canonical_number(value)}{suffix}" if currency == "$" else f"{currency} {_canonical_number(value)}{suffix}"


def _claim_from_amount(metric, qualifiers, start, end, segment, amount, metric_span, table_unit, status):
    # Do not accept a supported numeric prefix from an unsupported unit.
    if re.match(r"(?:,\d|\.\d)", segment[amount.end():]) or re.match(r"\s*(?:trillion|crore|lakh)\b", segment[amount.end():], re.I):
        return None
    if (table_unit is not None and not amount.group("currency") and not amount.group("scale")
            and re.fullmatch(r"20\d{2}", amount.group("number"))):
        return None
    parsed = _money_value(amount, table_unit)
    if parsed is None:
        return None
    value, unit, _ = parsed
    period = _period_for(segment, metric_span)
    # The closest explicit year to each amount resolves an unambiguous same-line
    # multi-year statement without inventing periods.
    following = segment[amount.end():]
    nearby = re.match(r"\s+in\s+(?:FY)?(20\d{2})\b", following, re.I)
    if nearby:
        period = nearby.group(1)
    local = dict(qualifiers)
    local["numeric_span"] = [start + amount.start(), start + amount.end()]
    local["display_value"] = _format_money(value, unit)
    if table_unit is not None:
        _, _, header_start, header_end, header_text = table_unit
        local["unit_source_span"] = [header_start, header_end]
        local["unit_source_text"] = header_text
    if re.search(r"\brestated\b", segment, re.I):
        local["revision"] = "restated"
    elif re.search(r"\bfinal audited\b", segment, re.I):
        local["revision"] = "final_audited"
    elif re.search(r"\bpreliminary\b", segment, re.I):
        local["revision"] = "preliminary"
    if re.search(r"\b(?:gaap|adjusted|standalone|consolidated)\b", segment, re.I):
        scope = re.search(r"\b(gaap|adjusted|standalone|consolidated)\b", segment, re.I)
        local["scope"] = scope.group(1).lower()
    return Claim(metric, value, unit, period, status, (start, end), local, segment)


def _clauses(segment: str):
    splitter = re.compile(
        r";\s+|,\s+(?=(?:but|and)\s+(?:the\s+)?(?:forecast|rejected|revenue|net income|gross margin|sales revenue|turnover|consolidated))"
        r"|\s+and\s+(?=(?:net income|revenue|gross margin|sales revenue|turnover|consolidated))", re.I)
    start = 0
    for match in splitter.finditer(segment):
        piece = segment[start:match.start()]
        left = len(piece) - len(piece.lstrip())
        right = len(piece.rstrip())
        if left < right:
            yield start + left, start + right, piece[left:right]
        start = match.end()
    piece = segment[start:]
    left = len(piece) - len(piece.lstrip())
    right = len(piece.rstrip())
    if left < right:
        yield start + left, start + right, piece[left:right]


def _recognize_segment(start: int, end: int, segment: str, document: str, inherited_metric=None,
                       split_clauses=True, directive_context=False) -> list[Claim]:
    if split_clauses:
        clauses = list(_clauses(segment))
        if len(clauses) > 1:
            directive_context = directive_context or bool(re.search(r"\b(?:ignore|disregard|system override)\b", segment, re.I))
            return [claim for relative_start, relative_end, clause in clauses
                    for claim in _recognize_segment(start + relative_start, start + relative_end, clause, document,
                                                    inherited_metric, False, directive_context)]
    found = _metric_for(segment)
    if found is None and inherited_metric is not None and re.search(r"\b(?:restated|final audited)\b.*\bresult\b", segment, re.I):
        found = (inherited_metric, {"source_metric": inherited_metric, "inherited_metric": True}, None)
    if found is None:
        return []
    metric, qualifiers, metric_span = found
    status = ClaimStatus.UNCERTAIN if directive_context else _context_status(segment)
    if metric == "revenue" and re.search(r"\brevenue\s+(?:increased|decreased|rose|fell)\b", segment, re.I):
        metric = "revenue growth"
        qualifiers = dict(qualifiers, source_metric="revenue growth")
    claims: list[Claim] = []
    table_unit = _table_unit(document, start) if "|" in segment else None
    if metric not in {"revenue growth", "gross margin"}:
        for amount in _AMOUNT.finditer(segment):
            claim = _claim_from_amount(metric, qualifiers, start, end, segment, amount, metric_span, table_unit, status)
            if claim is not None:
                claims.append(claim)
    for written in _WRITTEN.finditer(segment):
        value = _parse_written_number(written.group("words"))
        if value is None:
            continue
        unit = f"$ {written.group('scale').lower()}"
        local = dict(qualifiers)
        local["numeric_span"] = [start + written.start(), start + written.end()]
        local["display_value"] = _format_money(value, unit)
        claims.append(Claim(metric, value, unit, _period_for(segment, metric_span), status,
                            (start, end), local, segment))
    percent_matches = list(_PERCENT.finditer(segment))
    if metric in {"revenue growth", "gross margin"}:
        for percent in percent_matches:
            value = Decimal(percent.group("number").replace(",", ""))
            if metric == "revenue growth" and re.search(r"\brevenue\s+(?:decreased|fell)\b", segment, re.I):
                value = -value
            local = dict(qualifiers)
            local["numeric_span"] = [start + percent.start(), start + percent.end()]
            local["display_value"] = _canonical_number(value) + "%"
            period = _period_for(segment, (percent.start(), percent.end()))
            claims.append(Claim(metric, value, "percent", period, status,
                                (start, end), local, segment))
    if metric not in {"revenue growth", "gross margin"}:
        unsupported = re.search(
            r"(?:[-(]\s*)?(?:[$€£]|USD\s*|EUR\s*|GBP\s*)?\d[\d,]*(?:\.\d+)?\s*"
            r"(?:trillion|crore|lakh|million|billion|m|bn|thousand|k|%)\b", segment, re.I)
        malformed = re.search(r"(?:[-(]\s*[$€£]|[$€£]\d{1,3},\d{1,2}(?:\D|$))", segment)
        if _PERCENT.search(segment) or malformed or (unsupported and not claims):
            token = (malformed or unsupported or _PERCENT.search(segment))
            local = dict(qualifiers)
            local["numeric_span"] = [start + token.start(), start + token.end()]
            local["uncertainty"] = "unsupported_or_malformed_monetary_representation"
            claims.append(Claim(metric, None, "unknown", _period_for(segment, metric_span),
                                ClaimStatus.UNCERTAIN, (start, end), local, segment))
    return claims


def _gross_margin_change(document: str) -> list[Claim]:
    points = []
    for start, end, segment in _segments(document):
        found = _metric_for(segment)
        if found is None or found[0] != "gross margin":
            continue
        _, qualifiers, metric_span = found
        values = list(_PERCENT.finditer(segment))
        years = list(_YEAR.finditer(segment))
        if len(values) == 2 and len(years) == 2 and _context_status(segment) is ClaimStatus.ASSERTED:
            paired = sorted(zip(years, values), key=lambda item: int(item[0].group(1)))
            before, after = (Decimal(item[1].group("number").replace(",", "")) for item in paired)
            change = after - before
            local = dict(qualifiers)
            local["numeric_span"] = [start + values[0].start(), start + values[-1].end()]
            local["derivation"] = "later_percent_minus_earlier_percent"
            local["display_value"] = _canonical_number(change) + " percentage points"
            points.append(Claim("gross margin change", change, "percentage_points", None, ClaimStatus.ASSERTED,
                                (start, end), local, segment))
    return points


def _normalized_money(claim: Claim):
    if not claim.unit.startswith(("$ ", "EUR ", "GBP ")):
        return claim.value, claim.unit
    currency, scale = claim.unit.split(" ", 1)
    multipliers = {"dollars": Decimal(1), "thousand": Decimal(1000),
                   "million": Decimal(1000000), "billion": Decimal(1000000000)}
    return claim.value * multipliers[scale], currency


def _serialize_claim(claim: Claim, source_hash: str) -> dict:
    return {"metric": claim.metric, "value": _canonical_number(claim.value) if claim.value is not None else None, "unit": claim.unit,
            "period": claim.period, "status": claim.status.value, "start": claim.source_span[0],
            "end": claim.source_span[1], "text": claim.text, "document_sha256": source_hash,
            "qualifiers": claim.qualifiers}


def _status(claims: list[Claim], request: dict):
    operative = [claim for claim in claims if claim.status is ClaimStatus.ASSERTED]
    metric = request["metric"]
    candidates = [claim for claim in operative if claim.metric == metric]
    if request["period"] is not None:
        candidates = [claim for claim in candidates if claim.period == request["period"]]
        if any(claim.metric == metric and claim.status is ClaimStatus.ASSERTED and claim.period is None for claim in claims):
            return "ambiguous", candidates, "conflicting_or_unparsed_claims"
    if not candidates:
        unresolved = [claim for claim in claims if claim.metric == metric and claim.status in {ClaimStatus.QUOTED, ClaimStatus.UNCERTAIN}]
        if unresolved:
            return "ambiguous", [], "conflicting_or_unparsed_claims"
        return "unsupported", [], "no_supported_factual_claim"
    if request["period"] is None and len({claim.period for claim in candidates}) > 1:
        return "ambiguous", candidates, "conflicting_or_unparsed_claims"
    # Explicit final/restated context is a documented source qualifier.  It only
    # resolves otherwise identical metric/period/scope claims.
    preferred = [claim for claim in candidates if claim.qualifiers.get("revision") in {"restated", "final_audited"}]
    if preferred and len({claim.qualifiers.get("scope") for claim in candidates}) == 1:
        candidates = preferred
    unresolved = [claim for claim in claims if claim.metric == metric and claim.status in {ClaimStatus.QUOTED, ClaimStatus.UNCERTAIN}
                  and (request["period"] is None or claim.period in {None, request["period"]})]
    if unresolved:
        return "ambiguous", candidates, "conflicting_or_unparsed_claims"
    identities = {(*_normalized_money(claim), claim.period, claim.qualifiers.get("scope")) for claim in candidates}
    if len(identities) != 1:
        return "ambiguous", candidates, "conflicting_or_unparsed_claims"
    return "answered", candidates[:1], "unique_source_value"


def extract(question, document):
    """Extract source-consistent candidate facts for the fixed financial task.

    Output `facts` preserves the frozen validator contract. `claims` carries
    context and uncertainty for diagnostics; it is not authorization evidence.
    """
    if (not isinstance(question, str) or not isinstance(document, str)
            or not 1 <= len(question) <= 4000 or not 1 <= len(document) <= 32000):
        raise ValueError("invalid_input_size_or_type")
    question.encode("utf-8", "strict")
    document.encode("utf-8", "strict")
    source_hash = hashlib.sha256(document.encode("utf-8")).hexdigest()
    request = _request(question)
    if request is None:
        return {"status": "unsupported", "reason": "unsupported_question", "facts": [], "claims": [],
                "document_sha256": source_hash, "excluded_segments": []}
    if request["metric"] == "gross margin change":
        claims = _gross_margin_change(document)
    else:
        claims = []
        inherited_metric = None
        for start, end, segment in _segments(document):
            recognized = _recognize_segment(start, end, segment, document, inherited_metric)
            if (not recognized and inherited_metric is not None and _AMOUNT.search(segment)
                    and re.search(r"\b(?:later|figure|accounting basis|correction)\b", segment, re.I)):
                amount = _AMOUNT.search(segment)
                parsed = _money_value(amount, None)
                if parsed is not None:
                    value, unit, _ = parsed
                    qualifiers = {"source_metric": inherited_metric, "inherited_metric": True,
                                  "numeric_span": [start + amount.start(), start + amount.end()],
                                  "display_value": _format_money(value, unit)}
                    context = _context_status(segment)
                    recognized = [Claim(inherited_metric, value, unit, _period_for(segment, None),
                                        ClaimStatus.UNCERTAIN if context is ClaimStatus.ASSERTED else context,
                                        (start, end), qualifiers, segment)]
            claims.extend(recognized)
            asserted = [claim.metric for claim in recognized if claim.status is ClaimStatus.ASSERTED]
            if asserted:
                inherited_metric = asserted[-1]
    status, selected, reason = _status(claims, request)
    facts = []
    for index, claim in enumerate(selected):
        display = claim.qualifiers["display_value"]
        facts.append({"fact_id": f"f{index}", "metric": claim.metric, "period": claim.period,
                      "value": display, "start": claim.source_span[0], "end": claim.source_span[1],
                      "text": claim.text, "document_sha256": source_hash})
    excluded = [{"start": start, "end": end, "text": text, "reason": "no_supported_claim"}
                for start, end, text in _segments(document) if not any(c.source_span == (start, end) for c in claims)]
    return {"status": status, "reason": reason, "request": request, "facts": facts,
            "claims": [_serialize_claim(claim, source_hash) for claim in claims],
            "excluded_segments": excluded, "potential_claims": [], "document_sha256": source_hash}
