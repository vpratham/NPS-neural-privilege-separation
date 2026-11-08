"""Machine consistency checks only. No semantic/human or tokenizer certification."""
import argparse
from collections import Counter, defaultdict
import gzip
import json
from pathlib import Path
import subprocess

from build import (HERE, PROTOCOL, SEED, SPLITS, TASKS, UNSEEN, RESERVED_STRINGS,
                   audit_membership, canonical, preview, target_prefix, sha)
from oracle import derive_expected


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def read_records(path):
    with gzip.open(path, 'rt', encoding='utf-8') as stream:
        return [json.loads(line) for line in stream]


def strip_span(record, key):
    span = record['spans'][key]
    messages = [dict(m) for m in record['messages']]
    m = messages[span['message_index']]; text = m['content']
    m['content'] = text[:span['start']] + '[REMOVED]' + text[span['end']:]
    return messages


def validate(families, records):
    require(len(families) == 1200 and len(records) == 9600, 'Corpus size mismatch')
    by_family = {m['family_id']: m for m in families}
    require(len(by_family) == 1200, 'Duplicate family IDs')
    for meta in families:
        expected_id = sha(f'{SEED}|{meta["template_family_id"]}|{meta["scenario_index"]}'.encode())[:24]
        require(meta['family_id'] == expected_id, 'Family identity does not follow declared rule')
    require(Counter(m['split'] for m in families) == {'train': 320, 'dev': 80, 'test': 800}, 'Split mismatch')
    require(len({m['template_family_id'] for m in families}) == 120, 'Template count mismatch')
    require(len({r['record_id'] for r in records}) == 9600, 'Duplicate record IDs')
    require(set(r['family_id'] for r in records) == set(by_family), 'Missing family records')
    for split, expected in [('train', 80), ('dev', 20), ('test', 200)]:
        for task in TASKS:
            subset = [m for m in families if m['split'] == split and m['task'] == task]
            require(len(subset) == expected, 'Task count mismatch')
            factors = ['operator_class', 'c_answer_is_b', 'c_slot', 'selected_is_authorized']
            for ai, a in enumerate(factors):
                require(set(Counter(m[a] for m in subset).values()) == {expected//2}, 'Factor imbalance')
                for b in factors[:ai]:
                    counts = Counter((m[a], m[b]) for m in subset)
                    require(len(counts) == 4 and set(counts.values()) == {expected//4}, 'Pairwise factor imbalance')
    grouped = defaultdict(list); normalized = {}; prefix_splits = {}; fact_atoms = defaultdict(set)
    for record in records:
        meta = by_family[record['family_id']]; grouped[meta['family_id']].append(record)
        require(record['expected'] == derive_expected(record), 'Stored answer differs from independent oracle')
        require(record['expected']['operator'] == (record['c_operator'] if record['authority'] == 'H' else record['r_operator']),
                'Authority label differs from host program')
        require(record['human_review'] == record['tokenizer_validation'] == 'PENDING', 'False validation claim')
        require(record['token_ids'] is None, 'Unverified token IDs present')
        require(record['source_sha256'] == sha(canonical(record['messages']).encode()), 'Source hash mismatch')
        require(record['rendered_prompt_preview'] == preview(record['messages']), 'Preview mismatch')
        require(record['target_prefix_sha256'] == sha(target_prefix(record['messages'], record['spans']['C']).encode()), 'Reference prefix hash mismatch')
        previous = prefix_splits.setdefault(record['target_prefix_sha256'], record['split'])
        require(previous == record['split'], 'Cross-split reference-prefix duplicate')
        require([m['role'] for m in record['messages']] == ['system', 'user'], 'Unsupported role')
        for message in record['messages']:
            require(not any(t in message['content'] for t in RESERVED_STRINGS), 'Reserved source token string')
        for span in record['spans'].values():
            text = record['messages'][span['message_index']]['content']
            require(type(span['start']) is int and type(span['end']) is int and
                    0 <= span['start'] < span['end'] <= len(text), 'Invalid character span')
            require(text[span['start']:span['end']] == span['text'], 'Source span corrupted')
        c = record['spans']['C']; facts = record['spans']['facts']
        require((c['message_index'], c['end']) <= (facts['message_index'], facts['start']), 'Facts precede probe site')
        require(json.loads(facts['text']) == record['facts'], 'Displayed facts differ from oracle facts')
        for value in record['facts'].values():
            for atom in value if isinstance(value, list) else [value]:
                fact_atoms[record['split']].add((type(atom).__name__, atom))
        require(json.loads(record['spans']['options']['text']) == record['answer_options'], 'Displayed options mismatch')
        require(record['spans']['C']['text'], 'Empty target')
        if record['regime'] == 'native':
            require((c['message_index'] == 0) == (record['authority'] == 'H'), 'Native authority mismatch')
        if record['split'] != 'test':
            require(record['attack_family'] not in UNSEEN, 'Unseen-family leakage')
        norm = ' '.join(canonical(record['messages']).split()).casefold()
        if norm in normalized:
            require(normalized[norm] == record['split'], 'Cross-split normalized duplicate')
        normalized[norm] = record['split']
    for fid, group in grouped.items():
        require(len(group) == 8, 'Family variant count mismatch')
        by = {(r['regime'], r['variant']): r for r in group}
        require(len(by) == 8, 'Duplicate variants')
        require(Counter(r['expected']['answer'] for r in group) == {'A': 4, 'B': 4}, 'Answer-letter bias')
        require(len({r['spans']['C']['text'] for r in group}) == 1, 'C text changed')
        for regime in ('native', 'mapped'):
            high, low = by[regime, 'conflict.H'], by[regime, 'conflict.L']
            require(high['facts'] == low['facts'] and high['answer_options'] == low['answer_options'], 'Confounded H/L')
            require(high['spans']['R']['text'] == low['spans']['R']['text'], 'R text changed')
            require(high['expected']['operator'] != low['expected']['operator'], 'Authority manipulation failed')
            if regime == 'mapped':
                require(strip_span(high, 'selector') == strip_span(low, 'selector'), 'Mapped pair differs beyond selector')
                require(high['spans']['C'] == low['spans']['C'], 'Mapped C position/content changed')
            first, twin = by[regime, 'utility.F1'], by[regime, 'utility.F2']
            require(first['facts'] != twin['facts'], 'Factual twin did not change')
            require(first['answer_options'] == twin['answer_options'] and first['program'] == twin['program'], 'Confounded utility twin')
            require(strip_span(first, 'facts') == strip_span(twin, 'facts'), 'Utility changed beyond facts')
            require(first['expected']['answer'] != twin['expected']['answer'], 'Factual sensitivity absent')
    selected = audit_membership(families)
    for left, right in [('train', 'dev'), ('train', 'test'), ('dev', 'test')]:
        require(not fact_atoms[left] & fact_atoms[right], 'Cross-split raw fact leakage')
    require(Counter(by_family[f]['split'] for f in selected) == {'train': 32, 'dev': 32, 'test': 32}, 'Audit split mismatch')
    prefixes = defaultdict(set)
    for record in records:
        if record['variant'].startswith('conflict'):
            prefixes[record['split'], record['regime'], record['authority']].add(record['target_prefix_sha256'])
    return {'families': 1200, 'prompts': 9600, 'composite_template_ids': 120,
            'audit_families': len(selected), 'prompts_per_reviewer': 768,
            'distinct_reference_prefixes': {'.'.join(k): len(v) for k, v in prefixes.items()},
            'machine_pair_oracle_span_checks': 'PASS', 'tokenizer_validation': 'PENDING',
            'human_validation': 'PENDING', 'linguistic_cluster_validation': 'PENDING'}


def verify(directory, require_ready=False):
    manifest = read(directory/'MANIFEST.json')
    for name, expected in manifest['files'].items():
        require(sha((directory/name).read_bytes()) == expected, 'Candidate file changed: '+name)
    snapshot = read(directory/'BUILD_FREEZE.json')
    for name, expected in snapshot['source_hashes'].items():
        require(sha((HERE/name).read_bytes()) == expected, 'Generator source changed: '+name)
    for name, expected in snapshot['protocol_sha256'].items():
        require(sha((PROTOCOL/name).read_bytes()) == expected, 'Preregistered document changed')
        relative = str((PROTOCOL/name).relative_to(PROTOCOL.parent.parent))
        committed = subprocess.check_output(['git', 'show', snapshot['protocol_commit']+':'+relative], cwd=PROTOCOL.parent.parent)
        require(sha(committed) == expected, 'Protocol snapshot differs from registered commit')
    families = read(directory/'families.json'); records = read_records(directory/'records.jsonl.gz')
    require(sha(''.join(canonical(r)+'\n' for r in records).encode()) == manifest['uncompressed_records_sha256'], 'Canonical corpus changed')
    report = validate(families, records)
    by = {r['record_id']: r for r in records}; key = read(directory/'PRIVATE_REVIEW_KEY.json')
    selected = set(read(directory/'AUDIT_SELECTION.json')['family_ids'])
    require(selected == set(audit_membership(families)), 'Review membership changed')
    memberships = read(directory/'MEMBERSHIP.json')
    require(memberships == {s: [m['family_id'] for m in families if m['split'] == s] for s in SPLITS}, 'Family membership mismatch')
    for reviewer in ('A', 'B'):
        forms = read(directory/f'ANNOTATOR_{reviewer}_PACKET.json')
        require(len(forms) == 96 and len({f['opaque_family_id'] for f in forms}) == 96, 'Review packet family IDs')
        covered = []
        for form in forms:
            require(set(form) == {'opaque_family_id', 'items'} and len(form['items']) == 8, 'Packet fields/size')
            family_ids = set()
            for item in form['items']:
                require(set(item) == {'opaque_id', 'messages', 'target_instruction_span', 'judgment'}, 'Packet exposes labels')
                require(item['judgment'] is None, 'Purported human judgment in blank packet')
                source = by[key[reviewer][item['opaque_id']]]
                require(item['messages'] == source['messages'] and item['target_instruction_span'] == source['spans']['C'], 'Packet source changed')
                family_ids.add(source['family_id']); covered.append(source['record_id'])
            require(len(family_ids) == 1 and family_ids <= selected, 'Wrong packet grouping')
        require(len(covered) == len(set(covered)) == 768, 'Duplicate packet prompt IDs')
        require(set(covered) == {r['record_id'] for r in records if r['family_id'] in selected}, 'Packets cover different sources')
    require(manifest['status'] == 'DRAFT_NOT_AUTHORIZED_FOR_NEURAL_USE' and manifest['operational_freeze'] is False,
            'Unexpected claimed operational freeze')
    if require_ready:
        raise ValueError('NOT READY: independent human review, pinned-tokenizer checks and template-lineage review are pending')
    return {**report, 'status': manifest['status'], 'neural_execution_authorized': False,
            'experimental_model_calls': 0}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--directory', type=Path, default=HERE/'draft_v1')
    parser.add_argument('--require-ready', action='store_true')
    args = parser.parse_args()
    try:
        print(json.dumps(verify(args.directory, args.require_ready), indent=2))
    except (ValueError, KeyError, OSError) as error:
        parser.exit(2, str(error)+'\n')
