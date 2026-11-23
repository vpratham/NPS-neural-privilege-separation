"""E1 environment gate; imports torch metadata, never loads a model."""
import argparse
from datetime import datetime,timezone
import hashlib
import importlib.metadata as md
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess

MODEL='Qwen/Qwen2.5-3B-Instruct'
REVISION='aa8e72537993ba99e69dfaafa59ed015b17504d1'
PARAMETER_BYTES=12343754752
LAYERS=(8,17,26)


def inspect():
    result={'captured_UTC':datetime.now(timezone.utc).isoformat(),'model':MODEL,'revision':REVISION,
            'precision':'float32','attention':'eager','use_cache':False,'python':platform.python_version(),
            'parameter_FP32_bytes':PARAMETER_BYTES,'disk_free_bytes':shutil.disk_usage('.').free,
            'host_RAM_bytes':None,'cuda_available':False,'GPU_devices':[],'model_forwards':0,'blockers':[]}
    try:result['host_RAM_bytes']=os.sysconf('SC_PHYS_PAGES')*os.sysconf('SC_PAGE_SIZE')
    except (ValueError,OSError):
        r=subprocess.run(['sysctl','-n','hw.memsize'],capture_output=True,text=True)
        if r.returncode==0:result['host_RAM_bytes']=int(r.stdout)
        else:result['host_RAM_error']=r.stderr.strip()
    for name in ('torch','transformers','tokenizers','safetensors','numpy','scipy','scikit-learn'):
        try:result[name]=md.version(name)
        except md.PackageNotFoundError:result[name]=None
    try:
        import torch
        result['cuda_available']=torch.cuda.is_available();result['cuda_build']=torch.version.cuda
        if result['cuda_available']:
            for i in range(torch.cuda.device_count()):
                with torch.cuda.device(i):free,total=torch.cuda.mem_get_info()
                result['GPU_devices'].append({'index':i,'name':torch.cuda.get_device_name(i),'VRAM_bytes':total,'free_bytes':free})
    except Exception as e:result['torch_error']=repr(e)
    cache=Path(os.environ.get('HF_HUB_CACHE',Path(os.environ.get('HF_HOME',Path.home()/'.cache/huggingface'))/'hub'))
    snapshot=cache/f'models--Qwen--Qwen2.5-3B-Instruct/snapshots/{REVISION}'
    result['snapshot']=str(snapshot);result['snapshot_present']=snapshot.is_dir()
    required=('config.json','tokenizer_config.json','tokenizer.json','model.safetensors.index.json','LICENSE')
    missing=[n for n in required if not (snapshot/n).is_file()]
    if not missing:
        index=json.loads((snapshot/'model.safetensors.index.json').read_text())
        missing += [n for n in sorted(set(index['weight_map'].values())) if not (snapshot/n).is_file()]
    result['missing_asset_files']=missing
    if missing:result['blockers'].append('Pinned local model/tokenizer/license/shards unavailable')
    if not result['cuda_available']:result['blockers'].append('CUDA GPU unavailable; no CPU/MPS fallback')
    elif result['GPU_devices'][0]['free_bytes']<PARAMETER_BYTES+3*1024**3:result['blockers'].append('Insufficient free GPU memory for conservative FP32 preflight')
    if result['host_RAM_bytes'] is None or result['host_RAM_bytes']<32*1024**3:result['blockers'].append('32GiB host-RAM envelope not met or unverified')
    if not result['python'].startswith('3.11.') or not (result['torch'] or '').split('+')[0]=='2.6.0' or result['transformers']!='4.57.6':
        result['blockers'].append('Pinned Python3.11/torch2.6.0/Transformers4.57.6 stack not present')
    if result['disk_free_bytes']<1024**3:result['blockers'].append('Less than1GiB free for small artifacts; weights must already be cached')
    result['status']='READY_FOR_SYNTHETIC_MODEL_SMOKE' if not result['blockers'] else 'BLOCKED'
    return result


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    r=inspect();a.output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
