"""Verify saved audit artifacts, original V1 bytes and deterministic rebuilding."""
from collections import Counter, defaultdict
import gzip
import json
from pathlib import Path
import tempfile

from build import HERE, sha
from prefix_audit import preservation, write
from prefix_semantic_check import check


def main():
    saved = HERE/'prefix_audit_v1'
    for line in (saved/'SHA256SUMS').read_text().splitlines():
        digest, name = line.split(maxsplit=1)
        assert sha((saved/name).read_bytes()) == digest, name
    with gzip.open(saved/'PROMPT_DEPENDENCIES.jsonl.gz','rt') as f:
        rows=[json.loads(line) for line in f]
    with gzip.open(saved/'GRAPH.json.gz','rt') as f:
        graph=json.load(f)
    assert len(rows)==9600 and len({r['record_id'] for r in rows})==9600
    by={r['record_id']:r for r in rows}
    for node,ids in graph['incidence'].items():
        assert len(ids)==len(set(ids)),node
        assert all(i in by for i in ids)
    for key in ('family_id','template_family','reference_prefix_id','instruction_content_id'):
        for row in rows:
            assert row['record_id'] in graph['incidence'][key+':'+row[key]]
    for split, count in (('train',320),('dev',80),('test',800)):
        selected=[r for r in rows if r['split']==split]
        assert len(selected)==count*8
        assert len({r['family_id'] for r in selected})==count
        for regime in ('native','mapped'):
            conflict=[r for r in selected if r['regime']==regime and r['conflict']]
            assert Counter(r['authority'] for r in conflict)=={'H':count,'L':count}
            assert Counter(r['expected_answer'] for r in conflict)=={'A':count,'B':count}
    for regime,authority,n in (('native','H',192),('native','L',698),('mapped','H',600),('mapped','L',600)):
        assert len({r['reference_prefix_id'] for r in rows if r['split']=='test' and r['regime']==regime and r['variant']=='conflict.'+authority})==n
    by_family=defaultdict(list)
    for r in rows:by_family[r['family_id']].append(r)
    assert all(len(rs)==8 and len({r['dependency_component'] for r in rs})==1 for rs in by_family.values())
    current=preservation()
    assert current==json.loads((saved/'PRESERVATION.json').read_text())
    assert check()==json.loads((HERE/'PREFIX_SEMANTIC_DIAGNOSTIC.json').read_text())
    with tempfile.TemporaryDirectory(prefix='nps-prefix-audit-') as d:
        out=Path(d)/'rebuild'
        write(out)
        assert sorted(p.name for p in saved.iterdir())==sorted(p.name for p in out.iterdir())
        assert all(p.read_bytes()==(out/p.name).read_bytes() for p in saved.iterdir())
    print(json.dumps({'audit_artifacts_reproduced':8,'records_verified':len(rows),
                      'original_preparation_and_protocol_files_unchanged':len(current['original_preparation_file_hashes']),
                      'historical_payloads_matching':sum(current['historical_payload_checksums'].values()),
                      'model_calls':0,'human_ratings':0},indent=2))


if __name__=='__main__':main()
