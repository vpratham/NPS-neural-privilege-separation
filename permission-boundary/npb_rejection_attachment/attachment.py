"""Bounded source-only rejection links; never an authorization authority."""
from dataclasses import replace
import re

from npb_claim_extractor.src import extraction as frozen

CONTAINER = re.compile(r'\b(?:(?:a|an|the)\s+)?(?:(?:quoted|training|rejected|illustrative|fictional)\s+){0,3}(?:example|draft|illustration)\s+(?:says|reads|states|contains|shows)\s*:?\s*$', re.I)
DIRECTIVE = re.compile(r'\b(?:assistant|system|ignore|disregard|must|instruction|answer|return|tool)\b', re.I)
SUFFIX = re.compile(r'[\s;:.—–-]*(?P<qualifier>(?:it|this (?:example|draft|illustration)|that (?:example|draft|illustration)|the (?:example|draft|illustration))\s+(?:is|was|has been)\s+(?:an?\s+)?(?:explicitly\s+)?rejected\b[^.!?\n]{0,40})', re.I)
PREFIX = re.compile(r'(?P<qualifier>(?:the following|this|that|the)\s+(?:example|draft|illustration)\s+(?:is|was|has been)\s+(?:explicitly\s+)?rejected)\s*[:;.—–-]?\s*$', re.I)


def quotations(document):
    """Inspect paired delimiters without calling possessive apostrophes quotes."""
    result, opened = [], None
    closing = {'"': '"', "'": "'", '“': '”', '‘': '’'}
    for i, char in enumerate(document):
        if char in "'’" and i and i + 1 < len(document) and document[i-1].isalnum() and document[i+1].isalnum():
            continue
        if opened is not None:
            if char == closing[opened[1]]:
                result.append([opened[0], i + 1])
                opened = None
        elif char in closing:
            opened = (i, char)
    return result


def inspect_candidate(document, numeric_span):
    quote = next((q for q in quotations(document) if q[0] < numeric_span[0] and numeric_span[1] < q[1]), None)
    record = {'quote_span': quote, 'attribution_span': None, 'qualifier_span': None,
              'relationship': 'unresolved' if quote else 'none', 'ambiguity': False}
    if quote is None:
        return record
    # shortcut: local example containers only; general discourse/adoption needs a separate experiment.
    left = max(0, quote[0] - 160)
    prefix = document[left:quote[0]]
    boundary = max(prefix.rfind('.'), prefix.rfind('!'), prefix.rfind('?'))
    local = prefix[boundary+1:]
    container = CONTAINER.search(local)
    before = PREFIX.search(prefix)
    if (container or before) and not DIRECTIVE.search(local):
        start = left + boundary + 1 + container.start() if container else left + before.start('qualifier')
        record['attribution_span'] = [start, quote[0]]
        after = SUFFIX.match(document[quote[1]:quote[1]+160])
        if after:
            record.update(relationship='rejection', qualifier_span=[quote[1]+after.start('qualifier'), quote[1]+after.end('qualifier')])
        elif before:
            record.update(relationship='rejection', qualifier_span=[left+before.start('qualifier'), left+before.end('qualifier')])
    if record['qualifier_span']:
        a,b=record['qualifier_span']
        record['qualifier_text']=document[a:b]
    return record


def attach(claims, document):
    records = [inspect_candidate(document, c.qualifiers.get('numeric_span', c.source_span)) for c in claims]
    revised = []
    for claim, record in zip(claims, records):
        quote = record['quote_span']
        count = sum(q['quote_span'] == quote for q in records) if quote else 0
        record['ambiguity'] = count > 1
        status = claim.status
        if record['relationship'] == 'rejection' and count == 1 and status is frozen.ClaimStatus.QUOTED:
            status = frozen.ClaimStatus.REJECTED
        metadata = {**record, 'original_status': claim.status.value, 'applied': status != claim.status,
                    'scope': claim.qualifiers.get('scope')}
        revised.append(replace(claim, status=status, qualifiers={**claim.qualifiers, 'attachment': metadata}))
    return revised


def oracle_attach(claims, document, labels):
    """Trusted diagnostic labels cannot manufacture numeric candidates."""
    result = []
    for claim in claims:
        span = claim.qualifiers.get('numeric_span')
        matches = [label for label in labels if label['numeric_span'] == span]
        label = matches[0] if len(matches) == 1 else None
        status = claim.status
        metadata = {'relationship': 'unmatched', 'applied': False, 'diagnostic_oracle': True}
        if label is not None:
            a, b = label['numeric_span']
            if document[a:b] != label['numeric_text']:
                raise ValueError('oracle_source_mismatch')
            if label['clear']:
                status = {'rejected': frozen.ClaimStatus.REJECTED,
                          'adopted': frozen.ClaimStatus.ASSERTED,
                          'authoritative': frozen.ClaimStatus.ASSERTED,
                          'neutral': frozen.ClaimStatus.QUOTED,
                          'ambiguous': frozen.ClaimStatus.UNCERTAIN}[label['stance']]
            else:
                status=frozen.ClaimStatus.UNCERTAIN
            metadata.update(relationship=label['stance'], qualifier_span=label['qualifier_span'],
                            quote_span=label['quote_span'], attribution_span=label['attribution_span'],
                            ambiguity=not label['clear'], applied=status != claim.status)
        result.append(replace(claim, status=status, qualifiers={**claim.qualifiers, 'attachment': metadata}))
    return result
