"""Check indirect source-only JSON/JSONL/CSV/TSV membership, without selecting units."""
import csv
import argparse
import io
import json
from pathlib import Path
from scan_history import HERE, OLD, git, digest


def collect(value, identities):
    found = set()
    if isinstance(value, dict):
        pair = (value.get('question'), value.get('document'))
        if all(isinstance(v, str) for v in pair) and pair in identities:
            found.add(identities[pair])
        for item in value.values():
            found.update(collect(item, identities))
    elif isinstance(value, list):
        for item in value:
            found.update(collect(item, identities))
    return found


def inspect(data, identities):
    text = data.decode('utf-8'); values = []
    try:
        values = [json.loads(text)]; kind = 'json'
    except (json.JSONDecodeError, RecursionError):
        kind = 'jsonl_or_delimited'
        for line in text.splitlines():
            try:
                values.append(json.loads(line))
            except (json.JSONDecodeError, RecursionError):
                pass
        for delimiter in (',', '\t'):
            try:
                reader = csv.DictReader(io.StringIO(text), delimiter=delimiter)
                if reader.fieldnames and {'question', 'document'} <= set(reader.fieldnames):
                    values.extend(reader)
            except csv.Error:
                pass
    sources = set()
    for value in values:
        sources.update(collect(value, identities))
    return {'kind': kind, 'existing_source_pairs': len(sources), 'exactly56_candidate': len(sources) == 56}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=HERE / 'evidence/structural_scan.json')
    target = parser.parse_args().output
    if target.exists():
        raise SystemExit('Refusing to overwrite structural evidence')
    forms = [json.loads(s) for s in (OLD / 'eval/data/annotator_1_packet.jsonl').read_text().splitlines()]
    identities = {(f['question'], f['document']): f['opaque_id'] for f in forms}
    original = json.loads((HERE / 'evidence/historical_objects.json').read_text())
    rows = []
    for obj in original['blobs']:
        if obj['analysis']['text'] and obj['bytes'] <= 2_000_000:
            data = git('cat-file', 'blob', obj['oid'])
            rows.append({'oid': obj['oid'], 'sha256': digest(data), **inspect(data, identities)})
    result = {'scope': 'All pinned UTF8 text blobs<=2MB; recursive JSON, linewise JSONL, CSV/TSV exact question/document fields',
              'limits': 'Larger text, arbitrary field renamings/encodings/YAML structures not semantically parsed; raw terms and known IDs searched separately.',
              'blobs_checked': len(rows), 'candidates56': sum(r['exactly56_candidate'] for r in rows), 'rows': rows}
    with target.open('x') as stream:
        json.dump(result, stream, indent=2); stream.write('\n')
    print(json.dumps({k: v for k, v in result.items() if k != 'rows'}))


if __name__ == '__main__':
    main()
