"""Record actual lightweight checks after the bounded calibration finishes."""
from pathlib import Path
import ast
import hashlib
import json
import subprocess
import sys
import time
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from runner import HERE,save,read

ROOT=HERE.parents[2]
REL=str(HERE.relative_to(ROOT))


def main():
    commands=[
        ['python3','-m','unittest','discover','-s',REL+'/tests','-v'],
        ['python3','-m','unittest','discover','-s','experiments/nps_neural_authority/feasibility_a2','-v'],
        ['python3','-m','unittest','discover','-s','experiments/nps_neural_authority/data_preparation/readiness_v1','-v'],
        ['python3','-m','unittest','discover','-s','experiments/nps_neural_authority/data_preparation','-v'],
        ['python3',REL+'/scripts/validate_simulation.py'],
        ['python3','experiments/nps_neural_authority/feasibility_a2/verify.py'],
        ['git','diff','--check','--',REL],
    ]
    outputs=[]
    for cmd in commands:
        start=time.monotonic();r=subprocess.run(cmd,cwd=ROOT,text=True,capture_output=True)
        outputs.append({'argv':cmd,'exit_code':r.returncode,'elapsed_seconds':time.monotonic()-start,'stdout':r.stdout,'stderr':r.stderr})
        print('PASS' if r.returncode==0 else 'FAIL',' '.join(cmd),flush=True)
        if r.returncode:
            save(HERE/'results/VERIFICATION.json',{'status':'FAIL','commands':outputs});raise SystemExit(r.returncode)
    n=0
    for p in HERE.rglob('*.py'):
        tree=ast.parse(p.read_text(),filename=str(p));n+=1
        imports=[]
        for node in ast.walk(tree):
            if isinstance(node,ast.Import):imports += [x.name.split('.')[0] for x in node.names]
            elif isinstance(node,ast.ImportFrom):imports += [(node.module or '').split('.')[0]]
        if set(imports)&{'torch','transformers','ollama','openai','huggingface_hub'}:raise ValueError('Neural dependency introduced')
    checks={'status':'PASS','commands':outputs,'python_AST_files':n,'neural_dependency_imports':0,
            'report_names_checked':['COVERAGE_REPORT.md','POWER_REPORT.md','SAMPLE_SIZE_REPORT.md','JOINT_SUCCESS_REPORT.md','DESIGN_COMPARISON.md','A2_IMPLICATIONS.md','FINAL_DECISION.md']}
    for name in checks['report_names_checked']:
        if len((HERE/'results'/name).read_text().split())<100:raise ValueError('Missing substantive report: '+name)
    save(HERE/'results/VERIFICATION.json',checks)


if __name__=='__main__':main()
