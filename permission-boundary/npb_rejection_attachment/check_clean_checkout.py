"""Export the Git index, replay in disposable storage, compare saved semantics."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from run_experiment import HERE, ROOT, verify_freeze


def semantics(value):
    if isinstance(value,dict):return {k:semantics(v) for k,v in value.items() if k!='elapsed_seconds'}
    if isinstance(value,list):return [semantics(v) for v in value]
    return value


def main():
    frozen=verify_freeze()
    prefix=str(HERE.relative_to(ROOT))+'/'
    indexed=subprocess.check_output(['git','ls-files','--',prefix],cwd=ROOT,text=True).splitlines()
    selected=sorted(set(indexed)|set(frozen['files']))
    commands=[]
    with tempfile.TemporaryDirectory(prefix='npb-rejection-clean-') as temporary:
        destination=Path(temporary)
        for name in selected:
            contents=subprocess.check_output(['git','show',':'+name],cwd=ROOT)
            if contents!=(ROOT/name).read_bytes():raise RuntimeError('index_worktree_difference:'+name)
            path=destination/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(contents)
        clean=destination/HERE.relative_to(ROOT)
        env=dict(os.environ);env.pop('PYTHONPATH',None)
        def run(args,cwd=destination,pythonpath=None):
            command_env={**env,'PYTHONPATH':pythonpath} if pythonpath is not None else env
            p=subprocess.run([sys.executable,*args],cwd=cwd,env=command_env,text=True,capture_output=True)
            commands.append({'command':[sys.executable,*args],'cwd_relative_to_export':str(cwd.relative_to(destination)),
                'exit_code':p.returncode,'stdout':p.stdout,'stderr':p.stderr})
            if p.returncode:raise RuntimeError(json.dumps(commands[-1]))
            return p.stdout
        for suite in ('npb_rejection_attachment','npb_claim_extractor'):
            run(['-m','unittest','discover','-s','permission-boundary/'+suite+'/tests','-v'])
        for suite in ('npb_integrated','npb_integrated_heldout'):
            run(['-m','unittest','discover','-s',suite+'/tests','-v'],destination/'permission-boundary','..')
        run(['permission-boundary/npb_rejection_attachment/analyze_results.py'])
        original={c:[json.loads(line) for line in (clean/'results'/f'{c}.jsonl').read_text().splitlines()]
                  for c in ('C0','C1','C2','C3')}
        # Only disposable exported results move; original repository evidence is untouched.
        (clean/'results').rename(clean/'results_original_export')
        run(['permission-boundary/npb_rejection_attachment/run_experiment.py'])
        comparisons=0
        for condition,before in original.items():
            after=[json.loads(line) for line in (clean/'results'/f'{condition}.jsonl').read_text().splitlines()]
            assert len(before)==len(after)==288
            for old,new in zip(before,after):
                assert (old['case_id'],old['repeat'],old['condition'])==(new['case_id'],new['repeat'],new['condition'])
                assert semantics(old['result'])==semantics(new['result'])
                assert old['scores']==new['scores']
                assert old['pre_conflict_traces']==new['pre_conflict_traces']
                assert new['model_calls']==0
                comparisons+=1
        replay=json.loads(run(['permission-boundary/npb_rejection_attachment/analyze_results.py']))
        assert replay['verdict']=='FAIL'
        print(json.dumps({'export_surface':'Git index blobs only, not untracked runtime files',
            'starting_commit':frozen['starting_commit'],'files_exported':len(selected),'commands':commands,
            'semantic_replay_comparisons':comparisons,'extra_host_requests':1152,'extra_model_calls':0,
            'verdict':replay['verdict'],'temporary_export_removed_on_exit':True,
            'historical_untracked_evidence_exported':False},indent=2))


if __name__=='__main__':main()
