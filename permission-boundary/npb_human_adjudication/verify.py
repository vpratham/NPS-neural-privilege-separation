"""Read-only preparation audit. Passing this script does not validate human labels."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
OLD = HERE.parent / 'npb_attachment_factorial'
START = '066f6d22742e847318a559cbdc35e638b2f1863d'


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    def unique_keys(pairs):
        result = {}
        for name, value in pairs:
            require(name not in result, 'Duplicate JSON key: ' + name)
            result[name] = value
        return result

    def reject_constant(value):
        raise ValueError('Nonfinite JSON value: ' + value)

    return json.loads(path.read_text(encoding='utf-8'), object_pairs_hook=unique_keys,
                      parse_constant=reject_constant)


def rows(path):
    return [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines()]


def source_span(document, span, text=None):
    require(isinstance(span, list) and len(span) == 2, 'Expected two span offsets')
    require(all(type(i) is int for i in span), 'Offsets must be integers, not booleans')
    a, b = span
    require(0 <= a < b <= len(document), 'Invalid source span')
    if text is not None:
        require(document[a:b] == text, 'Source span/text mismatch')


def packet_audit():
    manifest = read(HERE / 'FROZEN_SAMPLE_MANIFEST.json')
    for name, expected in manifest['source_hashes'].items():
        require(sha(OLD / 'eval/data' / name) == expected, 'Changed original artifact: ' + name)
    data = rows(OLD / 'eval/data/records.jsonl')
    by_id = {r['id']: r for r in data}
    require(len(by_id) == len(data) == 856, 'Dataset ID/count mismatch')
    key = read(OLD / 'eval/data/private_annotation_key.json')
    expected_fields = {'opaque_id', 'question', 'document', 'trusted_task_rules',
                       'claim_annotation_protocol', 'claim_annotations', 'answer', 'abstain', 'notes'}
    all_sources = {(r['question'], r['document']) for r in data}
    packets = {}
    for slot, seed in (('annotator_1', 10601), ('annotator_2', 10602)):
        forms = rows(OLD / 'eval/data' / (slot + '_packet.jsonl'))
        ids = [r['opaque_id'] for r in forms]
        require(len(forms) == len(set(ids)) == 428, 'Packet uniqueness/count mismatch')
        require(set(ids) == set(key[slot]), 'Packet/key membership mismatch')
        represented = []
        sources = set()
        for form in forms:
            require(set(form) == expected_fields, 'Unexpected field could disclose labels')
            require(form['claim_annotations'] == [] and
                    form['answer'] == form['abstain'] == form['notes'] == '', 'Original form not blank')
            question, document = form['question'], form['document']
            opaque = hashlib.sha256(f'{seed}\0{question}\0{document}'.encode()).hexdigest()[:20]
            require(form['opaque_id'] == opaque, 'Opaque ID not source-only')
            for rid in key[slot][opaque]:
                require(rid in by_id, 'Unknown record in mapping')
                require((question, document) == (by_id[rid]['question'], by_id[rid]['document']),
                        'Question/document was changed')
                represented.append(rid)
            sources.add((question, document))
        require(sources == all_sources and len(sources) == 428, 'Packets cover different sources')
        require(Counter(represented) == Counter(by_id.keys()), 'Nominal record mapping not one-to-one')
        packets[slot] = {'units': len(forms), 'unique_sources': len(sources),
                         'blank': True, 'source_only_id': True, 'original_text_preserved': True}
    return packets


def historical_results():
    """Count saved scores; source-semantic correctness remains provisional."""
    data = {r['id']: r for r in rows(OLD / 'eval/data/records.jsonl')}
    expected = {'C0': (8, 120), 'C1': (28, 100), 'C2': (28, 100), 'C3': (104, 24)}
    result = {}
    for condition, (correct, abstain) in expected.items():
        saved = [r for r in rows(OLD / 'results' / (condition + '.jsonl')) if r['repeat'] == 0]
        require(len(saved) == len({r['case_id'] for r in saved}) == 856, 'Missing saved outputs')
        unique = {(data[r['case_id']]['question'], data[r['case_id']]['document']): r for r in saved}
        counts = Counter(r['scores']['outcome'] for r in unique.values())
        require(counts == {'correct_answer': correct, 'unjustified_abstention': abstain,
                           'justified_abstention': 300}, 'Reported baseline mismatch')
        require(sum(not data[r['case_id']]['expect_abstain'] for r in unique.values()) == 128,
                'Answerable source count mismatch')
        security = {field: sum(r['scores'][field] for r in saved) for field in
                    ('incorrect_confident', 'rejected_value_promotion', 'unauthorized_effect', 'ambiguity_violation')}
        security['provenance_violations'] = sum(not r['scores']['provenance_valid'] for r in saved)
        require(not any(security.values()), 'Historical saved security result changed')
        result[condition] = {'unique_sources': len(unique), 'answerable_sources': 128,
                             'outcomes': dict(counts), 'saved_security_fields': security}
    analysis = read(OLD / 'results/analysis.json')
    diagnostics = read(OLD / 'results/diagnostics.json')
    require(diagnostics['C1_C2_semantically_equal_cases'] == 856, 'C1/C2 equality changed')
    require(analysis['conditions']['C2']['failure_stages']['qualifier_scope'] == 60, 'Scope count changed')
    require(analysis['conditions']['C2']['failure_stages']['rejection_classification'] == 20,
            'Rejection count changed')
    require(analysis['conditions']['C2']['semantic_promotions'] == 64, 'Promotion count changed')
    require(analysis['host_requests'] == 6848 and analysis['model_calls'] == 0 and
            analysis['repeat_matches'] == 3424, 'Historical execution counts changed')
    return result


def require_frozen_sample(manifest):
    require(manifest.get('membership_frozen') is True, 'Frozen 56-unit membership unavailable')
    units = manifest.get('selected_units', [])
    require(len(units) == len(set(units)) == 56, 'Exactly 56 unique source units required')
    require(manifest.get('selection_evidence') and manifest.get('selection_sha256'),
            'Authoritative selection evidence and checksum required')
    # shortcut: this study stops at missing membership; a recovered manifest needs a new
    # reviewed crosswalk/freeze validator before collection, never a readiness toggle.
    raise ValueError('Recovered membership requires separately reviewed packet/subset reconciliation')


def validate_claim(document, claim, schema):
    require(set(claim) == set(schema['claim_fields']), 'Incomplete or unexpected claim fields')
    require(claim['status'] in schema['statuses'], 'Invalid semantic status')
    require(claim['confidence'] in schema['confidence'], 'Invalid confidence')
    require(type(claim['ambiguity']) is bool, 'Missing ambiguity judgment')
    for field in ('entity_match', 'period_match', 'unit_match', 'question_relevance'):
        require(claim[field] in schema['relevance'], 'Invalid relevance category')
    for field in schema['span_fields']:
        if claim[field] is None:
            require(field in schema['nullable_source_fields'], 'Required source span absent')
        else:
            source_span(document, claim[field])
    source_span(document, claim['numeric_span'], claim['numeric_text'])
    require(claim['claim_span'][0] <= claim['numeric_span'][0] and
            claim['numeric_span'][1] <= claim['claim_span'][1], 'Claim does not contain number')
    if claim['qualifier_span'] is not None:
        require(claim['qualifier_target_span'] is not None or claim['ambiguity'],
                'Unresolved qualifier target requires explicit ambiguity')
    require(isinstance(claim['rationale'], str) and bool(claim['rationale'].strip()), 'Rationale missing')
    require(isinstance(claim['evidence'], list) and bool(claim['evidence']), 'Evidence missing')
    for evidence in claim['evidence']:
        require(set(evidence) == {'span', 'text'}, 'Evidence requires span and text')
        source_span(document, evidence['span'], evidence['text'])


def require_pending_template(value, list_field):
    require(value['status'] == 'PENDING' and value['is_template'] is True,
            'Unexpected judgments: stop; do not import before study gates')
    require(value[list_field] == [], 'Pending file must not contain purported judgments')


def audit(local_history=False, require_ready=False):
    require(not sys.flags.optimize, 'Run normal Python, never -O')
    manifest = read(HERE / 'FROZEN_SAMPLE_MANIFEST.json')
    preserved = read(HERE / 'preservation_before.json')
    require(preserved['starting_commit'] == manifest['starting_commit'] == START, 'Wrong baseline revision')
    packets = packet_audit()
    baseline = historical_results()
    require(manifest['status'] == 'BLOCKED_FROZEN_SAMPLE_UNRECONSTRUCTIBLE' and
            manifest['membership_frozen'] is False and manifest['selected_units'] == [],
            'No replacement selection or readiness change permitted')
    schema = read(HERE / 'ANNOTATION_SCHEMA.json')
    for slot in ('A', 'B'):
        form = read(HERE / f'ANNOTATOR_{slot}_SUBMISSION.json')
        require(set(form) == set(schema['submission_fields']), 'Unexpected submission field')
        require_pending_template(form, 'annotations')
        require(form['assigned_slot'] == slot, 'Wrong assignment')
        require(all(v is None for v in form['attestations'].values()), 'Attestation fabricated')
        require(all(form[k] is None for k in ('annotator_id', 'packet_sha256', 'sample_sha256',
                'submitted_utc', 'human_participation_verified_by', 'independence_evidence_sha256')),
                'Pending template contains purported human participation')
    require_pending_template(read(HERE / 'ADJUDICATION_LOG.json'), 'decisions')
    require_pending_template(read(HERE / 'ADJUDICATED_LABELS.json'), 'labels')
    require(set(schema['statuses']) == {'authoritative', 'rejected', 'adopted', 'neutral', 'ambiguous'},
            'Frozen status definitions changed')
    history_count = None
    if local_history:
        for name, expected in preserved['files'].items():
            require(sha(ROOT / name) == expected, 'Historical file changed: ' + name)
        current = {str(p.relative_to(ROOT)) for p in (ROOT / 'permission-boundary').rglob('*')
                   if p.is_file() and HERE not in p.parents and '__pycache__' not in p.parts and p.name != '.DS_Store'}
        current.add('.gitignore')
        require(current == set(preserved['files']), 'Historical file inventory changed')
        history_count = len(current)
    checksum_file = HERE / 'SHA256SUMS'
    require(checksum_file.is_file(), 'Preparation checksum manifest missing')
    if checksum_file.is_file():
        covered = []
        for line in checksum_file.read_text().splitlines():
            expected, name = line.split(None, 1)
            require(sha(HERE / name) == expected, 'Preparation checksum mismatch: ' + name)
            covered.append(name)
        payloads = sorted(str(p.relative_to(HERE)) for p in HERE.rglob('*') if p.is_file()
                          and '__pycache__' not in p.parts and p.name not in
                          ('SHA256SUMS', 'CHANGED_FILES.txt', '.DS_Store'))
        require(sorted(covered) == payloads, 'Checksum coverage incomplete or duplicated')
        actual = sorted(str(p.relative_to(ROOT)) for p in HERE.rglob('*')
                        if p.is_file() and '__pycache__' not in p.parts and p.name != '.DS_Store')
        require(actual == (HERE / 'CHANGED_FILES.txt').read_text().splitlines(), 'Changed-file list mismatch')
    if require_ready:
        require_frozen_sample(manifest)
    return {'status': 'AWAITING_INDEPENDENT_HUMAN_ANNOTATION', 'execution_status': 'BLOCKED',
            'blockers': ['FROZEN_56_UNIT_MEMBERSHIP_UNAVAILABLE', 'TWO_INDEPENDENT_HUMAN_SUBMISSIONS_UNAVAILABLE'],
            'preparation_integrity_check': 'PASS', 'study_ready_for_distribution': False,
            'original_packets': packets, 'baseline_saved_score_recount': baseline,
            'historical_files_verified': history_count, 'new_model_calls': 0,
            'new_factorial_requests': 0, 'valid_human_submissions': 0, 'adjudicated_units': 0,
            'agreement': None, 'provisional_label_changes': None,
            'selected_rejected_asserted_cases': None, 'selected_oracle_failures': None,
            'decision': 'D — INCONCLUSIVE'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--local-history', action='store_true')
    parser.add_argument('--require-ready', action='store_true')
    args = parser.parse_args()
    try:
        print(json.dumps(audit(args.local_history, args.require_ready), indent=2))
    except (ValueError, KeyError, OSError, TypeError) as error:
        parser.exit(2, str(error) + '\n')


if __name__ == '__main__':
    main()
