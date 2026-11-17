"""Read-only provenance, completed-cell and independent arithmetic checks."""
from pathlib import Path
import json
import subprocess
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from runner import HERE,cells,read,digest,frozen,one,summarize,canonical
from calibration import load_design,synthetic_design

ROOT=HERE.parents[2]


def validate():
    source=frozen();baseline=read(HERE/'BASELINE_MANIFEST.json')
    for name,sha in baseline['tracked_worktree_sha256'].items():
        if digest(ROOT/name)!=sha:raise ValueError('Historical worktree modified: '+name)
    manifest=read(HERE/'results/RUN_MANIFEST.json')
    if manifest['status']!='COMPLETE_BOUNDED':raise ValueError('Calibration incomplete')
    d=load_design();count=0;reproduced=0
    for stage in ('coverage','precision','power','sample_size'):
        summaries=read(HERE/'results'/f'{stage.upper()}_SUMMARY.json')
        expected=[]
        for name,case,method,R,B,K in cells(stage):
            path=HERE/'results/checkpoints'/f'{stage}__{name}__{method}.json.gz'
            cell=read(path)
            assert cell['source_freeze_sha256']==source and len(cell['replicates'])==R
            assert manifest['checkpoint_sha256'][path.name]==digest(path)
            expected.append(summarize(cell));count+=1
            # One independently re-executed seeded replicate from EVERY cell.
            actual=one(stage,name,case,method,0,B,synthetic_design(K) if K else d)
            assert canonical(actual)==canonical(cell['replicates'][0]),path.name
            reproduced+=1
        assert canonical(expected)==canonical(summaries),stage
    sys.path.insert(0,str(HERE.parent/'data_preparation'))
    from prefix_audit import preservation
    from verify_candidate_v2 import verify
    previous=preservation();v2=verify(HERE.parent/'data_preparation/draft_v2')
    return {'historical_tracked_files_unchanged':len(baseline['tracked_worktree_sha256']),
            'historical_neural_authority_files_unchanged':sum(n.startswith('experiments/nps_neural_authority/') for n in baseline['tracked_worktree_sha256']),
            'historical_payload_checksums_matching':sum(previous['historical_payload_checksums'].values()),
            'Candidate_V2':v2,'completed_cells':count,'seeded_replicates_exactly_reproduced':reproduced,
            'summaries_recomputed':'PASS','all_frozen_simulation_sources':'PASS',
            'model_calls':0,'human_judgments':0,'A2_adopted':False}


if __name__=='__main__':print(json.dumps(validate(),indent=2))
