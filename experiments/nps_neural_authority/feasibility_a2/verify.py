"""Verify planning artifacts and old evidence; never execute a model."""
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]


def verify():
    baseline=json.loads((HERE/'BASELINE.json').read_text())
    for name,digest in baseline['frozen_files'].items():
        raw=(ROOT/name).read_bytes()
        assert hashlib.sha256(raw).hexdigest()==digest,name
        assert raw==subprocess.check_output(['git','show',baseline['base_commit']+':'+name]),name
    spec=importlib.util.spec_from_file_location('feasibility_calculate',HERE/'calculate.py')
    calc=importlib.util.module_from_spec(spec);spec.loader.exec_module(calc)
    saved=json.loads((HERE/'ANALYTICAL_ESTIMATES.json').read_text())
    assert calc.calculate()==saved
    sys.path.insert(0,str(HERE.parent/'data_preparation'))
    from prefix_audit import preservation
    from verify_candidate_v2 import verify as verify_v2
    v2=verify_v2(HERE.parent/'data_preparation/draft_v2')
    history=preservation()
    names=('MODEL_SELECTION_EVIDENCE.md','HARDWARE_FEASIBILITY.md','FORWARD_BUDGET_AUDIT.md',
           'DEPENDENCY_POWER_DECISION.md','AMENDMENT_A2_RECOMMENDATION.md','EXPERIMENT_EXECUTION_PLAN.md','GO_NO_GO_REPORT.md')
    for name in names:assert len((HERE/name).read_text().split())>=150,name
    assert saved['actual_model_forwards']==0 and not saved['A2_adopted'] and not saved['primary_model_changed']
    return {'base_commit':baseline['base_commit'],'prior_files_byte_identical':len(baseline['frozen_files']),
            'historical_payload_checksums_matching':sum(history['historical_payload_checksums'].values()),
            'V2':v2,'required_reports':len(names),'analytical_reproduction':'PASS',
            'verdict':'C_REDESIGN','A2_adopted':False,'actual_model_forwards':0,'human_judgments_created':0}


if __name__=='__main__':print(json.dumps(verify(),indent=2))
