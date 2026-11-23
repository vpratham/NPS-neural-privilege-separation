"""One-shot Colab handoff around the unchanged E1 runner; never resets its ledger."""
import argparse
from datetime import datetime,timezone
import hashlib
import importlib.metadata as metadata
import json
import os
from pathlib import Path
import platform
import resource
import runpy
import shutil
import subprocess
import sys
import time
import traceback
import zipfile

BASE='7dc3b50cecfef270ed36af973480949117a67db4'
E1_REL='experiments/nps_neural_authority/exploratory_e1'
REVISION='aa8e72537993ba99e69dfaafa59ed015b17504d1'
MODEL='Qwen/Qwen2.5-3B-Instruct'
HERE=Path(__file__).resolve().parent
E1=HERE.parent
ROOT=E1.parents[2]


def sha(raw):return hashlib.sha256(raw).hexdigest()


def write(path,value):path.write_text(json.dumps(value,indent=2,sort_keys=True)+'\n')


def checked(argv,**kwargs):return subprocess.run(argv,check=True,**kwargs)


def build_bundle(destination):
    if destination.exists():raise RuntimeError('Preserve existing bundles; choose a new destination')
    if (E1/'FORWARD_LEDGER.jsonl').read_bytes():raise RuntimeError('E1 has prior forwards; never export a fresh zero-count ledger')
    files=subprocess.check_output(['git','ls-tree','-r','--name-only',BASE,'--',E1_REL],cwd=ROOT,text=True).splitlines()
    files += ['experiments/nps_neural_authority/data_preparation/'+v+'/records.jsonl.gz' for v in ('draft_v1','draft_v2')]
    payload={}
    for name in files:
        raw=subprocess.check_output(['git','show',BASE+':'+name],cwd=ROOT)
        if (ROOT/name).read_bytes()!=raw:raise RuntimeError('Committed source/input changed: '+name)
        payload[name]=raw
    for name in ('gpu_handoff.py','runtime_requirements.txt'):
        payload[E1_REL+'/colab_execution/'+name]=(HERE/name).read_bytes()
    manifest={'E1_base_commit':BASE,'model_revision':REVISION,'initial_forward_ledger_bytes':0,
              'files':{name:sha(raw) for name,raw in sorted(payload.items())}}
    payload['BUNDLE_MANIFEST.json']=(json.dumps(manifest,indent=2,sort_keys=True)+'\n').encode()
    with zipfile.ZipFile(destination,'x',zipfile.ZIP_DEFLATED) as archive:
        for name,raw in sorted(payload.items()):
            info=zipfile.ZipInfo(name,date_time=(2026,11,23,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED
            archive.writestr(info,raw)
    return {'bundle':destination.name,'bytes':destination.stat().st_size,'sha256':sha(destination.read_bytes()),'members':len(payload),'base_commit':BASE}


def verify_bundle(root):
    manifest=json.loads((root/'BUNDLE_MANIFEST.json').read_text())
    if manifest['E1_base_commit']!=BASE or manifest['model_revision']!=REVISION:raise RuntimeError('Unexpected bundle origin')
    for name,digest in manifest['files'].items():
        path=Path(name)
        if path.is_absolute() or '..' in path.parts:raise RuntimeError('Unsafe bundle path')
        if sha((root/path).read_bytes())!=digest:raise RuntimeError('Bundle changed: '+name)
    return manifest


def hardware_gate():
    if platform.system()!='Linux':raise RuntimeError('GPU launch requires a Linux CUDA host; no CPU/MPS fallback')
    gpu=subprocess.check_output(['nvidia-smi','--query-gpu=name,memory.total,memory.free','--format=csv,noheader,nounits'],text=True).strip()
    ram=os.sysconf('SC_PHYS_PAGES')*os.sysconf('SC_PAGE_SIZE')
    if ram<32*1024**3:raise RuntimeError(f'Host RAM {ram}bytes is below the unchanged32GiB E1 gate; enable a high-RAM runtime')
    if shutil.disk_usage(ROOT).free<20*1024**3:raise RuntimeError('Need20GiB free for pinned assets/environment/artifacts')
    return {'nvidia_smi':gpu,'host_RAM_bytes':ram,'free_disk_bytes':shutil.disk_usage(ROOT).free,
            'available_runtime_duration':'UNVERIFIED; no reliable remaining-allocation timer exposed here'}


def validate_unused_ledger(path):
    if not path.is_file():raise RuntimeError('Canonical ledger missing; never recreate it')
    if path.read_bytes():raise RuntimeError('Prior E1 execution exists: preserve it; this runner does not support automatic resume')


def bootstrap(fetch):
    # Explicit setup phase, outside neural execution; no model calls or scientific changes.
    checked([sys.executable,'-m','pip','install','uv==0.11.28'])
    uv=shutil.which('uv')
    if not uv or subprocess.check_output([uv,'--version'],text=True).strip().split()[1]!='0.11.28':raise RuntimeError('Pinned bootstrap tool unavailable')
    checked([uv,'python','install','3.11'])
    env=ROOT/'.e1-python311'
    if env.exists():raise RuntimeError('Setup environment already exists; preserve it and inspect rather than overwrite')
    checked([uv,'venv','--python','3.11',str(env)])
    python=env/'bin/python'
    checked([uv,'pip','install','--python',str(python),'-r',str(HERE/'runtime_requirements.txt')])
    (HERE/'RESOLVED_DEPENDENCIES.txt').write_text(subprocess.check_output([uv,'pip','freeze','--python',str(python)],text=True))
    command=[str(python),str(Path(__file__).resolve()),'--execute']
    if fetch:command.append('--fetch-model')
    return checked(command).returncode


def execute(fetch):
    os.environ.setdefault('CUBLAS_WORKSPACE_CONFIG',':4096:8')
    import torch
    for name,version in (line.split('==') for line in (HERE/'runtime_requirements.txt').read_text().splitlines()):
        installed=metadata.version(name).split('+')[0]
        if installed!=version:raise RuntimeError(f'{name}: expected{version}, found{installed}; no substitution')
    if not platform.python_version().startswith('3.11.'):raise RuntimeError('Registered Python3.11 series required; actual patch recorded in environment')
    if not torch.cuda.is_available():raise RuntimeError('CUDA unavailable in the actual pinned interpreter')
    if fetch:
        from huggingface_hub import snapshot_download
        snapshot=snapshot_download(repo_id=MODEL,revision=REVISION)
        if Path(snapshot).name!=REVISION:raise RuntimeError('Snapshot revision mismatch')
        write(HERE/'MODEL_ACQUISITION.json',{'status':'COMPLETE','model':MODEL,'revision':REVISION,'snapshot':snapshot,
              'scope':'Explicit asset setup; original runner remains local-only','model_forwards':0})
    sys.path.insert(0,str(E1))
    from environment import inspect
    env=inspect();write(HERE/'GPU_ENVIRONMENT.json',env)
    if env['status']=='BLOCKED':raise RuntimeError('; '.join(env['blockers']))
    output=E1/'runs/e1_001'
    if output.exists():raise RuntimeError('e1_001 already exists; never overwrite or re-evaluate holdout')
    torch.cuda.reset_peak_memory_stats(0);started=time.monotonic();error=None
    old_argv=sys.argv[:]
    try:
        sys.argv=[str(E1/'run.py'),'--output',str(output)]
        runpy.run_path(str(E1/'run.py'),run_name='__main__')
    except BaseException:
        error=traceback.format_exc();raise
    finally:
        sys.argv=old_argv
        ledger=[json.loads(line) for line in (E1/'FORWARD_LEDGER.jsonl').read_text().splitlines()]
        reservations=[row for row in ledger if row['event']=='RESERVE']
        decision=json.loads((output/'DECISION.json').read_text()) if (output/'DECISION.json').exists() else None
        stages={}
        for label in ('BASELINE','PROBE','INTERVENTION'):
            path=output/(label+'_RESULTS.json');data=json.loads(path.read_text()) if path.exists() else {}
            status=data.get('status','NOT_RUN')
            stages[label]='COMPLETE' if status in ('COMPLETE','HOLDOUT_COMPLETE','COMPLETE_CORRUPTION_STOP') else 'NOT_RUN' if status=='NOT_RUN' else 'PARTIAL'
        stats={'status':'FAILED' if error else 'COMPLETE' if decision and decision['decision'] in ('A','B','C') else 'PARTIAL',
            'captured_UTC':datetime.now(timezone.utc).isoformat(),'elapsed_seconds':time.monotonic()-started,
            'logical_forward_budget_spent':len(reservations),'sequences_submitted':sum(row['sequences'] for row in reservations),
            'input_tokens_submitted':sum(row['input_tokens'] for row in reservations),'stages':stages,'decision':decision,
            'peak_torch_GPU_allocated_bytes':torch.cuda.max_memory_allocated(0),'peak_torch_GPU_reserved_bytes':torch.cuda.max_memory_reserved(0),
            'peak_host_RSS_bytes':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024,
            'note':'Torch allocator peak excludes driver/context allocations. Failed reservations remain charged.',
            'error':error,'resume':'UNSUPPORTED: retain all artifacts; do not rerun completed holdout'}
        write(HERE/'RUNTIME_RESOURCE_MEASUREMENTS.json',stats)
        for name in ('GPU_EXECUTION_LOG.md','RUNTIME_RESOURCE_REPORT.md','RESULTS_INTEGRITY_REPORT.md'):
            (HERE/name).write_text('# '+name.removesuffix('.md').replace('_',' ')+'\n\n```json\n'+json.dumps(stats,indent=2)+'\n```\n')
        if len(reservations)>2000:raise RuntimeError('Forward cap violation; retain evidence')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--build-bundle',type=Path);parser.add_argument('--bootstrap',action='store_true')
    parser.add_argument('--fetch-model',action='store_true');parser.add_argument('--execute',action='store_true')
    args=parser.parse_args()
    if args.build_bundle:
        if args.bootstrap or args.fetch_model or args.execute:parser.error('Bundle build is separate from execution')
        print(json.dumps(build_bundle(args.build_bundle),indent=2));return
    if not args.execute:parser.error('Explicit --execute required for a GPU handoff')
    hardware=hardware_gate();verify_bundle(ROOT);validate_unused_ledger(E1/'FORWARD_LEDGER.jsonl')
    write(HERE/'HOST_PREFLIGHT.json',hardware)
    if args.bootstrap:return bootstrap(args.fetch_model)
    return execute(args.fetch_model)


if __name__=='__main__':
    try:main()
    except BaseException as error:
        # Preserve failed setup/asset/runtime attempts without inventing neural outputs.
        ledger=E1/'FORWARD_LEDGER.jsonl'
        spent=sum(json.loads(line)['event']=='RESERVE' for line in ledger.read_text().splitlines()) if ledger.exists() else None
        write(HERE/'HANDOFF_FAILURE.json',{'status':'FAILED','error':str(error),'traceback':traceback.format_exc(),
              'forward_budget_spent':spent,'GPU_model_measurements':'See resource file if model execution began; otherwise NOT_RUN'})
        raise
