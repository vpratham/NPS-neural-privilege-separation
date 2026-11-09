"""Readiness evidence checks; no command in this file runs a neural model."""
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

HERE=Path(__file__).resolve().parent
DATA=HERE.parent
ROOT=DATA.parents[2]


def read(path):return json.loads(path.read_text())


def load(name):
    spec=importlib.util.spec_from_file_location(name,HERE/(name+'.py'))
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module


def verify():
    baseline=read(HERE/'FROZEN_INPUT_BASELINE.json')
    for name,digest in baseline['tracked_experiment_files'].items():
        raw=(ROOT/name).read_bytes()
        if hashlib.sha256(raw).hexdigest()!=digest:raise ValueError('Frozen file changed: '+name)
        if raw!=subprocess.check_output(['git','show',baseline['base_commit']+':'+name]):raise ValueError('Baseline mismatch: '+name)
    sys.path.insert(0,str(DATA))
    from verify_candidate_v2 import verify as verify_v2
    from prefix_audit import preservation
    checked=verify_v2(DATA/'draft_v2')
    with gzip.open(DATA/'prefix_audit_v2/PROMPT_DEPENDENCIES.jsonl.gz','rt') as f:
        rows=[r for r in map(json.loads,f) if r['split']=='test' and r['regime']=='native' and r['variant']=='conflict.H']
    assert len(rows)==800 and len({r['reference_prefix_id'] for r in rows})==324
    assert len({r['dependency_component'] for r in rows})==48
    review=load('human_review')
    raw_a,a=review.packet('A');raw_b,b=review.packet('B')
    assert not a.keys()&b.keys()
    key=read(DATA/'draft_v2/PRIVATE_REVIEW_KEY.json')
    assert {key['A'][i] for i in a}=={key['B'][i] for i in b}
    power=load('power_readiness')
    assert power.calculate()==read(HERE/'POWER_SENSITIVITY.json')
    for name in ('HUMAN_REVIEW_READINESS.md','TOKENIZER_RUNTIME_VALIDATION.md','DEPENDENCY_POWER_VALIDATION.md','NEURAL_EXECUTION_GATE.md'):
        assert len((HERE/name).read_text().split())>=150,name
    old=preservation()
    return {'base_commit':baseline['base_commit'],'committed_experiment_files_unchanged':len(baseline['tracked_experiment_files']),
            'historical_payload_checksums_matching':sum(old['historical_payload_checksums'].values()),
            'V2':checked,'native_H_test_prefixes':324,'test_prefix_connected_blocks':48,
            'reviewer_packet_sha256':{'A':hashlib.sha256(raw_a).hexdigest(),'B':hashlib.sha256(raw_b).hexdigest()},
            'human_review_status':'HUMAN_REVIEW_PENDING','actual_human_judgments':0,
            'neural_model_calls':0,'Candidate_V2_activations_collected':0,'verdict':'BLOCKED'}


if __name__=='__main__':print(json.dumps(verify(),indent=2))
