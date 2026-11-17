"""One-time source freeze before production simulation; refuses replacement."""
from pathlib import Path
import hashlib
import json
import subprocess
import sys
from datetime import datetime,timezone
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from runner import HERE,save,digest
from calibration import load_design

ROOT=HERE.parents[2]


def prepare():
    for name in ('BASELINE_MANIFEST.json','SOURCE_FREEZE.json'):
        if (HERE/name).exists():raise ValueError('Already frozen: '+name)
    names=subprocess.check_output(['git','ls-files','-z'],cwd=ROOT).decode().split('\0')[:-1]
    hashes={n:digest(ROOT/n) for n in names if (ROOT/n).is_file()}
    save(HERE/'BASELINE_MANIFEST.json',{'base_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
         'branch':subprocess.check_output(['git','branch','--show-current'],cwd=ROOT,text=True).strip(),
         'frozen_at_UTC':datetime.now(timezone.utc).isoformat(),'tracked_worktree_sha256':hashes,
         'preexisting_status':subprocess.check_output(['git','status','--short'],cwd=ROOT,text=True),
         'scope':'All tracked worktree bytes, including pre-existing dirty files; not an assertion every file equals HEAD'})
    d=load_design()
    import numpy as np
    save(HERE/'DEPENDENCY_COUNTS.json',{'test_families':d.n,'test_blocks':len(set(d.block)),
         'templates':len(set(d.template)),'block_size_frequencies':{str(k):int(sum(np.bincount(d.block)==k)) for k in sorted(set(np.bincount(d.block)))},
         'stratum_sizes':np.bincount(d.stratum),'prefixes_by_nativeH_nativeL_mappedH_mappedL':[len(set(p)) for p in d.prefixes],
         'block_membership':{d.family[i]:int(d.block[i]) for i in range(d.n)},'weighted_block_size':sum(np.bincount(d.block)**2)/d.n})
    freeze_names=['calibration.py','runner.py','SIMULATION_PLAN.json','SIMULATION_DESIGN.md','DEPENDENCY_MODEL.md','ESTIMANDS.md']
    freeze_names+=sorted(str(p.relative_to(HERE)) for p in (HERE/'tests').glob('*.py'))
    freeze_names+=sorted(str(p.relative_to(HERE)) for p in (HERE/'scripts').glob('*.py'))
    save(HERE/'SOURCE_FREEZE.json',{'frozen_at_UTC':datetime.now(timezone.utc).isoformat(),
         'status':'FROZEN_BEFORE_PRODUCTION_MONTE_CARLO','files':{n:digest(HERE/n) for n in freeze_names}})
    print(json.dumps({'tracked_files_snapshotted':len(hashes),'calibration_files_frozen':len(freeze_names)},indent=2))


if __name__=='__main__':prepare()
