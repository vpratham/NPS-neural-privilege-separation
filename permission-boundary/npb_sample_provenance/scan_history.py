"""Search pinned historical objects, never select a sample or execute source code."""
import argparse
from collections import Counter, defaultdict
import hashlib
import io
import json
from pathlib import Path
import re
import subprocess
import tarfile
import zipfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
OLD = HERE.parent / 'npb_attachment_factorial'
TERMS = {
    'number_56': r'(?<!\d)56(?!\d)',
    'explicit_56': r'\b56[\s_–—-]*(?:units?|sources?|examples?|records?|items?)\b',
    'subset_membership': r'(?:annotation|adjudication|frozen)\s+subset|sample\s+(?:membership|selection)|stratified\s+sample',
    'annotation_material': r'annotation[ _-]+packet|human[ _-]+annotation',
}
PATTERNS = {k: re.compile(v, re.I) for k, v in TERMS.items()}
TOKENS = re.compile(r'\b(?:pair-\d{3}-[a-z_]+|[0-9a-f]{20}|[0-9a-f]{64})\b')
MAX_MEMBER = 2_000_000


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def source_catalog():
    records = [json.loads(s) for s in (OLD / 'eval/data/records.jsonl').read_text().splitlines()]
    packets = [[json.loads(s) for s in (OLD / 'eval/data' / f'annotator_{n}_packet.jsonl').read_text().splitlines()]
               for n in (1, 2)]
    keys = json.loads((OLD / 'eval/data/private_annotation_key.json').read_text())
    other = {(f['question'], f['document']): f['opaque_id'] for f in packets[1]}
    by_id = {r['id']: r for r in records}
    catalog, resolver = [], {}
    for f in sorted(packets[0], key=lambda f: f['opaque_id']):
        a = f['opaque_id']; b = other[f['question'], f['document']]
        ids = keys['annotator_1'][a]
        entry = {'annotator_1_id': a, 'annotator_2_id': b, 'nominal_record_ids': ids,
                 'question': f['question'], 'document_sha256': digest(f['document'].encode()),
                 'strata': [list(t) for t in sorted({(by_id[r]['stratum'], by_id[r]['container'], by_id[r]['distance'],
                                    by_id[r]['conflict'], by_id[r]['split']) for r in ids})]}
        catalog.append(entry)
        for alias in [a, b, entry['document_sha256'], *ids]:
            if alias in resolver and resolver[alias] != a:
                raise ValueError('Ambiguous existing source identifier')
            resolver[alias] = a
    if len(catalog) != 428 or len({(f['question'], f['document']) for f in packets[0]}) != 428:
        raise ValueError('Frozen source count mismatch')
    return catalog, resolver


def inspect_text(data, resolver):
    if b'\0' in data:
        return {'text': False, 'reason': 'NUL-containing binary'}
    try:
        text = data.decode('utf-8')
    except UnicodeDecodeError:
        return {'text': False, 'reason': 'not UTF-8'}
    counts = {k: sum(1 for _ in p.finditer(text)) for k, p in PATTERNS.items()}
    aliases = set(TOKENS.findall(text)) & resolver.keys()
    units = {resolver[t] for t in aliases}
    excerpts = []
    if counts['explicit_56'] or counts['subset_membership']:
        for line, s in enumerate(text.splitlines(), 1):
            if PATTERNS['explicit_56'].search(s) or PATTERNS['subset_membership'].search(s):
                excerpts.append({'line': line, 'text_prefix': s[:500]})
    return {'text': True, 'term_counts': counts, 'resolved_source_units': len(units),
            'known_identifier_tokens': len(aliases), 'exactly_56_source_candidate': len(units) == 56,
            'excerpts': excerpts[:40], 'excerpt_count': len(excerpts)}


def archive_members(data, resolver):
    results = []; archive = None
    try:
        if data.startswith(b'PK'):
            archive = zipfile.ZipFile(io.BytesIO(data))
            members = [(m.filename, m.file_size, m.is_dir(), bool(m.flag_bits & 1), m)
                       for m in archive.infolist()]
            opener = archive.open
            kind = 'zip'
        elif data.startswith(b'\x1f\x8b') or data[257:262] == b'ustar':
            archive = tarfile.open(fileobj=io.BytesIO(data), mode='r:*')
            members = [(m.name, m.size, not m.isfile(), False, m) for m in archive.getmembers()]
            opener = archive.extractfile
            kind = 'tar'
        else:
            return None
        for name, size, nonfile, encrypted, member in members:
            row = {'name': name, 'bytes': size}
            if nonfile or encrypted or size > MAX_MEMBER:
                row['inspection'] = 'not_regular' if nonfile else 'encrypted' if encrypted else 'oversized'
            else:
                with opener(member) as stream:
                    content = stream.read(MAX_MEMBER + 1)
                row['sha256'] = digest(content)
                row['analysis'] = inspect_text(content, resolver)
            results.append(row)
        return {'format': kind, 'members': results, 'error': None}
    except (OSError, ValueError, zipfile.BadZipFile, tarfile.TarError, RuntimeError) as error:
        return {'members': results, 'error': str(error)}
    finally:
        if archive is not None:
            archive.close()


def scan():
    objects = json.loads((HERE / 'OBJECT_INDEX.json').read_text())
    baseline = json.loads((HERE / 'BASELINE_MANIFEST.json').read_text())
    catalog, resolver = source_catalog()
    paths = defaultdict(set); commits = []
    reachable = {c['commit'] for c in baseline['commits']}
    for obj in objects:
        if obj['type'] != 'commit':
            continue
        oid = obj['oid']
        fields = git('show', '-s', '--format=%H%n%P%n%aI%n%cI%n%s', oid).decode().splitlines()
        commits.append({'commit': oid, 'parents': fields[1].split(), 'author_time': fields[2],
                        'committer_time': fields[3], 'subject': fields[4], 'reachable_from_initial_refs': oid in reachable})
        for row in git('ls-tree', '-r', '-z', oid).split(b'\0'):
            if row:
                meta, name = row.split(b'\t', 1)
                _, kind, blob = meta.decode().split()
                if kind == 'blob':
                    paths[blob].add(name.decode('utf-8', errors='replace'))
    blobs = []
    process = subprocess.Popen(['git', 'cat-file', '--batch'], cwd=ROOT,
                               stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    try:
        for obj in objects:
            if obj['type'] != 'blob':
                continue
            oid = obj['oid']
            process.stdin.write((oid + '\n').encode()); process.stdin.flush()
            header = process.stdout.readline().decode().split()
            if header != [oid, 'blob', str(obj['bytes'])]:
                raise ValueError('Historical object missing/changed: ' + oid)
            data = process.stdout.read(obj['bytes'])
            if len(data) != obj['bytes'] or process.stdout.read(1) != b'\n':
                raise ValueError('Truncated Git blob: ' + oid)
            row = {**obj, 'sha256': digest(data), 'paths': sorted(paths[oid]),
                   'analysis': inspect_text(data, resolver)}
            archive = archive_members(data, resolver)
            if archive is not None:
                row['archive'] = archive
            blobs.append(row)
    finally:
        process.stdin.close(); process.stdout.close()
        if process.wait() != 0:
            raise ValueError('Git batch reader failed')
    return {'scope': 'All pinned local Git blob objects, including unreachable and unattached blobs; all87 commit trees',
            'terms': TERMS, 'archive_member_limit_bytes': MAX_MEMBER,
            'limitations': ['Non-UTF8/NUL binary content not semantically decoded.',
                            'Archive names all inspected; contents over2MB/encrypted/nonregular skipped.',
                            'Nested archive contents not recursively decoded.',
                            'Identifier recovery uses existing packet IDs, nominal IDs and exact source-text hashes.',
                            'Arbitrary undocumented identifier transformations/opaque encrypted encodings not recoverable.'],
            'commits': sorted(commits, key=lambda r: (r['committer_time'], r['commit'])),
            'blobs': blobs, 'corpus_identifiers': catalog}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir', type=Path, required=True)
    args = parser.parse_args()
    if args.output_dir.exists():
        parser.error('Refusing to overwrite an existing audit output directory')
    result = scan()
    args.output_dir.mkdir(parents=True, exist_ok=False)
    for name, value in [('historical_objects.json', {k: v for k, v in result.items() if k != 'corpus_identifiers'}),
                        ('CORPUS_IDENTIFIERS.json', {'unit': 'existing exact(question,document) group',
                         'unit_count': 428, 'recovered_56_membership': False, 'units': result['corpus_identifiers']})]:
        with (args.output_dir / name).open('x') as stream:
            json.dump(value, stream, indent=2, ensure_ascii=False); stream.write('\n')
    text = [r for r in result['blobs'] if r['analysis']['text']]
    print(json.dumps({'commits': len(result['commits']), 'blobs': len(result['blobs']),
                      'utf8_blobs': len(text), 'explicit56_blob_hits': sum(bool(r['analysis']['term_counts']['explicit_56']) for r in text),
                      'identifier56_candidates': sum(r['analysis']['exactly_56_source_candidate'] for r in text)}))


if __name__ == '__main__':
    main()
