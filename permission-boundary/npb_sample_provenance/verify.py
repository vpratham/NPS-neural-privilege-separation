"""Verify provenance evidence/preservation, not semantic labels or security efficacy."""
import hashlib
import json
from pathlib import Path
import subprocess
from scan_history import HERE, ROOT, OLD, git, source_catalog, digest


def check(condition, message):
    if not condition:
        raise ValueError(message)


def read(path):
    return json.loads(path.read_text())


def verify_reference(ref):
    raw = git('cat-file', 'blob', ref['blob'])
    check(digest(raw) == ref['sha256'], 'Historical reference checksum mismatch')
    check(raw.decode().splitlines()[ref['line'] - 1] == ref['text_at_line'], 'Historical line mismatch')
    if ref['commit']:
        oid = git('rev-parse', ref['commit'] + ':' + ref['path']).decode().strip()
        check(oid == ref['blob'], 'Commit/path does not resolve to recorded blob')
    else:
        check(git('cat-file', '-t', ref['blob']).strip() == b'blob', 'Unattached reference absent')


def checksums(directory):
    count = 0
    for line in (directory / 'SHA256SUMS').read_text().splitlines():
        expected, name = line.split(None, 1)
        check(digest((directory / name).read_bytes()) == expected, 'Changed payload: ' + name)
        count += 1
    return count


def verify():
    baseline = read(HERE / 'BASELINE_MANIFEST.json')
    for name, sha in baseline['historical_files'].items():
        check(digest((ROOT / name).read_bytes()) == sha, 'Historical file changed: ' + name)
    check(baseline['starting_commit'] == '5fc3a39e2ff52f20bf39c6d59a9784824e69e452', 'Wrong baseline')
    check(not baseline['working_tree_clean'] and bool(baseline['initial_status']), 'Dirty baseline misreported')
    subprocess.run(['git', 'merge-base', '--is-ancestor', baseline['starting_commit'], 'HEAD'], cwd=ROOT, check=True)
    objects = read(HERE / 'OBJECT_INDEX.json')
    actual = subprocess.check_output(['git', 'cat-file', '--batch-check=%(objectname) %(objecttype) %(objectsize)'],
                                     input=''.join(o['oid'] + '\n' for o in objects), cwd=ROOT, text=True)
    expected = ''.join(f"{o['oid']} {o['type']} {o['bytes']}\n" for o in objects)
    check(actual == expected, 'Pinned historical objects absent or metadata changed')
    history = read(HERE / 'evidence/historical_objects.json')
    for record in history['commits']:
        lines = git('show', '-s', '--format=%H%n%P%n%aI%n%cI%n%s', record['commit']).decode().splitlines()
        check(lines == [record['commit'], ' '.join(record['parents']), record['author_time'],
                        record['committer_time'], record['subject']], 'Commit chronology mismatch')
    inventory = read(HERE / 'EVIDENCE_INVENTORY.json')
    for ref in inventory['entries']:
        verify_reference(ref)
    draft = next(r for r in inventory['entries'] if r['id'] == 'unattached_draft_proposal')
    check(digest((HERE / draft['preserved_copy']).read_bytes()) == draft['sha256'], 'Draft copy changed')
    catalog, _ = source_catalog()
    saved = read(HERE / 'evidence/CORPUS_IDENTIFIERS.json')
    check(saved['units'] == catalog and saved['unit_count'] == 428 and
          saved['recovered_56_membership'] is False, 'Corpus catalog confused with membership')
    prep = HERE.parent / 'npb_human_adjudication'
    prep_prior = read(prep / 'preservation_before.json')
    for name, expected_sha in prep_prior['files'].items():
        check(digest((ROOT / name).read_bytes()) == expected_sha, 'Earlier historical file changed')
    prep_checksums = checksums(prep)
    factorial_checksums = checksums(OLD)
    for name in ('RECOVERED_56_MEMBERSHIP.json', 'MEMBERSHIP_HASHES.json',
                 'ANNOTATOR_A_PACKET.json', 'ANNOTATOR_B_PACKET.json'):
        check(not (HERE / name).exists(), 'Forbidden replacement/recovered packet in outcomeC')
    check(inventory['outcome'] == 'C — UNRECOVERABLE', 'Outcome changed without evidence')
    check(not inventory['explicit_membership_candidates'] and not inventory['complete_historical_selectors'],
          'Candidate requires new review; do not silently retain C')
    check(not any(b['analysis'].get('exactly_56_source_candidate') for b in history['blobs']), 'Unreviewed candidate')
    structural = read(HERE / 'evidence/structural_scan.json')
    check(structural['candidates56'] == 0 and structural['blobs_checked'] == len(structural['rows']),
          'Indirect membership scan changed')
    payloads = sorted(str(p.relative_to(HERE)) for p in HERE.rglob('*') if p.is_file()
                      and '__pycache__' not in p.parts and p.name not in ('SHA256SUMS', 'CHANGED_FILES.txt'))
    listed = [line.split(None, 1)[1] for line in (HERE / 'SHA256SUMS').read_text().splitlines()]
    check(sorted(listed) == payloads, 'New checksum coverage incomplete')
    checksums(HERE)
    changed = sorted(str(p.relative_to(ROOT)) for p in HERE.rglob('*')
                     if p.is_file() and '__pycache__' not in p.parts)
    check(changed == (HERE / 'CHANGED_FILES.txt').read_text().splitlines(), 'Changed-file list mismatch')
    return {'baseline': baseline['starting_commit'], 'historical_files_unchanged': len(baseline['historical_files']),
            'prior_preparation_historical_files_unchanged': len(prep_prior['files']),
            'prior_preparation_checksums': prep_checksums, 'factorial_checksums': factorial_checksums,
            'available_commit_objects': len(history['commits']), 'pinned_blob_objects': len(history['blobs']),
            'source_units': len(catalog), 'recovered_units': None, 'provenance_outcome': 'C',
            'human_annotation': 'NOT STARTED', 'scientific_verdict': 'D — INCONCLUSIVE',
            'new_system_requests': 0, 'experimental_model_calls': 0}


if __name__ == '__main__':
    print(json.dumps(verify(), indent=2))
