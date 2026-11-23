"""Read-only E1 preparation checks; no model or probe execution."""
import hashlib
import json
from pathlib import Path
import sys
from dataset import make_dataset
from run import overlap_check

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def verify():
    baseline=json.loads((HERE/'BASELINE_MANIFEST.json').read_text())
    for name,digest in baseline['tracked_worktree_sha256'].items():
        if sha(ROOT/name)!=digest:raise ValueError('Historical worktree changed: '+name)
    freeze=json.loads((HERE/'SOURCE_FREEZE.json').read_text())
    for name,digest in freeze['sha256'].items():
        if sha(HERE/name)!=digest:raise ValueError('Frozen E1 source/input changed: '+name)
    old=json.loads((HERE/'blocked_run_001/SOURCE_FREEZE_AT_PREFLIGHT.json').read_text())
    for name,digest in old['sha256'].items():
        archived=HERE/'blocked_run_001/preparation_sources'/(name.replace('/','__')+'.txt')
        if sha(archived if archived.exists() else HERE/name)!=digest:raise ValueError('Original preflight provenance changed: '+name)
    rows=[json.loads(line) for line in (HERE/'cases.jsonl').read_text().splitlines()]
    if rows!=make_dataset():raise ValueError('Generator is not byte/record reproducible')
    expected=''.join(json.dumps(row,sort_keys=True)+'\n' for row in rows)
    if expected!=(HERE/'cases.jsonl').read_text():raise ValueError('Noncanonical data bytes')
    manifest=json.loads((HERE/'DATASET_MANIFEST.json').read_text())
    if sha(HERE/'cases.jsonl')!=manifest['sha256']:raise ValueError('Dataset hash mismatch')
    overlap=overlap_check(rows)
    if overlap!=json.loads((HERE/'OVERLAP_CHECK.json').read_text()) or any(overlap['matches'].values()):raise ValueError('Frozen data overlap discrepancy')
    for name in ('BASELINE_RESULTS.json','PROBE_RESULTS.json','INTERVENTION_RESULTS.json'):
        if json.loads((HERE/name).read_text())['status']!='NOT_RUN':raise ValueError('Unexpected preparation result')
    if (HERE/'FORWARD_LEDGER.jsonl').read_bytes()!=b'':raise ValueError('Preparation ledger is not empty; verify actual execution separately')
    sys.path.insert(0,str(HERE.parent/'data_preparation'))
    from prefix_audit import preservation
    old=preservation()
    return {'status':'PASS','historical_tracked_files_unchanged':len(baseline['tracked_worktree_sha256']),
            'historical_payload_checksums_matching':sum(old['historical_payload_checksums'].values()),
            'prepared_families':120,'prepared_inputs':len(rows),'split_families':manifest['split_families'],
            'exact_normalized_overlap':overlap['matches'],'source_and_dataset_reproducibility':'PASS',
            'actual_model_forwards':0,'actual_E1_probe_fits':0,'neural_results':'NOT_RUN',
            'actual_model_hook_validation':'NOT_RUN','actual_human_annotations':0,'original_blocked_preflight_source_preserved':'PASS'}


if __name__=='__main__':print(json.dumps(verify(),indent=2))
