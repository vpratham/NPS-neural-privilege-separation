"""Read-only package/cache inventory; never imports torch or runs a model."""
import argparse
from datetime import datetime,timezone
import hashlib
import importlib.metadata as metadata
import json
import os
from pathlib import Path
import platform
import shutil
import sys

HERE=Path(__file__).resolve().parent
REVISION='aa8e72537993ba99e69dfaafa59ed015b17504d1'


def inspect(host_ram_bytes):
    packages={}
    for name in ('torch','transformers','tokenizers','safetensors','numpy','scipy','scikit-learn','huggingface-hub'):
        try:
            dist=metadata.distribution(name)
            packages[name]={'version':dist.version,'location':str(dist.locate_file(''))}
        except metadata.PackageNotFoundError:packages[name]={'version':None}
    cache=Path(os.environ.get('HF_HUB_CACHE',Path(os.environ.get('HF_HOME',Path.home()/'.cache/huggingface'))/'hub'))
    snapshot=cache/f'models--Qwen--Qwen2.5-3B-Instruct/snapshots/{REVISION}'
    installed_source=None
    if packages['transformers']['version']:
        source=Path(packages['transformers']['location'])/'transformers/models/qwen2/modeling_qwen2.py'
        if source.exists():installed_source={'path':str(source),'sha256':hashlib.sha256(source.read_bytes()).hexdigest()}
    return {'captured_utc':datetime.now(timezone.utc).isoformat(),'python':sys.version,'executable':sys.executable,
            'platform':platform.platform(),'packages':packages,'model_revision':REVISION,'host_ram_bytes':host_ram_bytes,
            'host_ram_evidence':'sysctl -n hw.memsize read outside sandbox; value supplied to this inventory, not measured by a model',
            'nvidia_smi':shutil.which('nvidia-smi'),'CUDA_runtime_probed':False,'GPU_total_memory_bytes':None,
            'checked_effective_hub_cache':str(cache),'pinned_snapshot_present':snapshot.exists(),
            'snapshot_files':[str(p.relative_to(snapshot)) for p in snapshot.rglob('*') if p.is_file()] if snapshot.exists() else [],
            'other_caches_searched':False,'installed_qwen2_source':installed_source,
            'model_or_torch_modules_imported':False,'model_calls':0,'GPU_initializations':0,'assets_downloaded':False}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--host-ram-bytes',type=int,required=True);p.add_argument('--output',type=Path,required=True)
    args=p.parse_args()
    if args.host_ram_bytes<=0:p.error('RAM observation must be positive')
    with args.output.open('x') as f:json.dump(inspect(args.host_ram_bytes),f,indent=2);f.write('\n')
