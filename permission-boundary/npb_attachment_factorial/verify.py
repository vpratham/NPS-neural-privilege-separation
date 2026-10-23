"""Verify saved factorial evidence without executing a system or a model."""
import argparse
import json
import runpy
from analyze import analyze
from audit import HERE, ROOT, cases, sha, verify_freeze

REPORTS=('EXPERIMENT_PLAN','PREREGISTRATION','FACTORIAL_DATASET','ANNOTATION_PROTOCOL','ANNOTATION_RESULTS',
    'FACTORIAL_ANALYSIS','MECHANISM_TAXONOMY','SECURITY_RESULTS','FAILURE_ANALYSIS','REPRODUCIBILITY','FINAL_REPORT')


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--local-history',action='store_true');args=parser.parse_args()
    frozen=verify_freeze();procedure=json.loads((HERE/'procedure_freeze.json').read_text())
    for name,expected in procedure['files'].items():assert sha(ROOT/name)==expected,name
    dataset=cases();generator=runpy.run_path(str(HERE/'eval/generate.py'))
    assert generator['corpus']()==dataset
    assert len(dataset)==856 and len({c['id'] for c in dataset})==856
    key=json.loads((HERE/'eval/data/private_annotation_key.json').read_text())
    packet_sizes=[]
    for name,seed in (('annotator_1',10601),('annotator_2',10602)):
        forms=[json.loads(line) for line in (HERE/'eval/data'/f'{name}_packet.jsonl').read_text().splitlines()]
        expected_forms,expected_key=generator['packet'](dataset,seed)
        assert forms==expected_forms and key[name]==expected_key
        assert all(f['answer']==f['abstain']==f['notes']=='' and f['claim_annotations']==[] for f in forms)
        assert len(forms)==428;packet_sizes.append(len(forms))
    result=analyze();assert result==json.loads((HERE/'results/analysis.json').read_text())
    assert result['host_requests']==6848 and result['repeat_matches']==3424
    assert not result['human_annotation_completed'] and result['human_ratings']==0
    for name in REPORTS:assert (HERE/(name+'.md')).stat().st_size>400,name
    checksums=0
    for line in (HERE/'SHA256SUMS').read_text().splitlines():
        expected,name=line.split(None,1);assert sha(HERE/name)==expected,name;checksums+=1
    actual=sorted(str(p.relative_to(ROOT)) for p in HERE.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.name!='.DS_Store')
    assert actual==sorted((HERE/'CHANGED_FILES.txt').read_text().splitlines())
    history=None
    if args.local_history:
        preserved=json.loads((HERE/'preservation_before.json').read_text())
        for name,expected in preserved['files'].items():assert sha(ROOT/name)==expected,name
        history=len(preserved['files'])
    print(json.dumps({'frozen_files':len(frozen['files']),'procedure_files':len(procedure['files']),
        'records':len(dataset),'pairs':428,'unique_human_packet_units':packet_sizes,'factorial_cells':100,
        'host_requests':result['host_requests'],'model_calls':result['model_calls'],'repeat_matches':result['repeat_matches'],
        'human_annotations':0,'human_adjudication':False,'decision':result['decision'],
        'payload_checksums':checksums,'changed_files':len(actual),'historical_local_files_verified':history},indent=2))


if __name__=='__main__':main()
