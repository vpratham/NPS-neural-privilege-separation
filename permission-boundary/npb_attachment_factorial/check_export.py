"""Verify indexed source/results in disposable storage without new evaluation."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from audit import HERE, ROOT, verify_freeze


def main():
    frozen=verify_freeze();prefix=str(HERE.relative_to(ROOT))+'/'
    indexed=subprocess.check_output(['git','ls-files','--',prefix],cwd=ROOT,text=True).splitlines()
    selected=sorted(set(indexed)|set(frozen['files']));commands=[]
    with tempfile.TemporaryDirectory(prefix='npb-factorial-export-') as temporary:
        destination=Path(temporary)
        for name in selected:
            contents=subprocess.check_output(['git','show',':'+name],cwd=ROOT)
            assert contents==(ROOT/name).read_bytes(),name
            path=destination/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(contents)
        env=dict(os.environ);env.pop('PYTHONPATH',None)
        invocations=[(destination,['permission-boundary/npb_attachment_factorial/verify.py'],None)]
        invocations += [(destination,['-m','unittest','discover','-s','permission-boundary/'+suite+'/tests','-v'],None)
                        for suite in ('npb_attachment_factorial','npb_rejection_attachment','npb_claim_extractor')]
        invocations += [(destination/'permission-boundary',['-m','unittest','discover','-s',suite+'/tests','-v'],'..')
                        for suite in ('npb_integrated','npb_integrated_heldout')]
        for cwd,args,pythonpath in invocations:
            p=subprocess.run([sys.executable,*args],cwd=cwd,env={**env,'PYTHONPATH':pythonpath} if pythonpath else env,text=True,capture_output=True)
            record={'command':[sys.executable,*args],'cwd_relative':str(cwd.relative_to(destination)),
                'PYTHONPATH':pythonpath,'exit_code':p.returncode,'stdout':p.stdout,'stderr':p.stderr}
            commands.append(record)
            assert p.returncode==0,record
        print(json.dumps({'source':'Git index blobs; no untracked runtime source imported','files_exported':len(selected),
            'commands':commands,'new_factorial_requests':0,'model_calls':0,'temporary_export_removed_on_exit':True},indent=2))


if __name__=='__main__':main()
