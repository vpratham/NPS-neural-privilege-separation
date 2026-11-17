"""Checkpointed, seeded Monte Carlo; simulated data only."""
import argparse
import gzip
import hashlib
import json
import os
from pathlib import Path
import platform
import resource
import subprocess
import time
from calibration import HERE,SEED,generate,inference,load_design,seed,summary_metrics,synthetic_design
import numpy as np
from scipy import stats


def canonical(x):
    def convert(v):
        if isinstance(v,np.ndarray):return v.tolist()
        if isinstance(v,np.generic):return v.item()
        raise TypeError(type(v).__name__)
    return (json.dumps(x,sort_keys=True,indent=2,default=convert,allow_nan=False)+'\n').encode()


def save(path,value,compressed=False):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    raw=canonical(value)
    if compressed:raw=gzip.compress(raw,mtime=0)
    tmp=path.with_suffix(path.suffix+'.tmp');tmp.write_bytes(raw);os.replace(tmp,path)


def read(path):
    raw=Path(path).read_bytes()
    if str(path).endswith('.gz'):raw=gzip.decompress(raw)
    return json.loads(raw)


def digest(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def frozen():
    manifest=read(HERE/'SOURCE_FREEZE.json')
    for name,sha in manifest['files'].items():
        if digest(HERE/name)!=sha:raise ValueError('Frozen calibration source changed: '+name)
    return digest(HERE/'SOURCE_FREEZE.json')


def cells(stage):
    plan=read(HERE/'SIMULATION_PLAN.json')
    methods=['template_bootstrap','block_bootstrap','hierarchical_bootstrap','cluster_robust_t']
    if stage in ('coverage','precision'):
        names=plan[stage+'_cases']
        for name in names:
            for method in (methods if stage=='coverage' else methods[:2]):
                yield name,plan['cases'][name],method,plan[stage+'_R'],plan[stage+'_B'],None
    elif stage=='power':
        for name,case in plan['power_cases'].items():
            yield name,case,'cluster_robust_t',plan['power_R'],0,None
    elif stage=='sample_size':
        for k in plan['sample_blocks']:
            for rho in (0,.1):
                for label,delta,specificity in [('moderate',.15,.08),('strong',.20,.10)]:
                    case={'dependence':'block','rho':rho,'delta':delta,'specificity':specificity,'loss':0,'auc':[.9,.9]}
                    name=f'{label}_K{k}_rho{rho}'
                    yield name,case,'cluster_robust_t',plan['sample_R'],0,k
    else:raise ValueError(stage)


def one(stage,name,case,method,rep,B,design):
    rng=np.random.default_rng(seed(stage,name,'DGP',rep));x,scores,truth=generate(case,design,rng)
    out=inference(x,scores,design,method,np.random.default_rng(seed(stage,name,method,rep)),B)
    metrics=summary_metrics(out,truth)
    metrics.update({'replicate':rep,'p':out['p'],'lower':out['lower'],'upper':out['upper'],
                    'lo95':out['lo95'],'hi95':out['hi95'],
                    'contrast_variances':x.var(0,ddof=1),
                    'primary_utility_contrast_covariance':np.cov(x[:,0],x[:,16],ddof=1)[0,1],
                    'nonzero_mirror_averaged_primary_contrast_fraction':np.mean(x[:,0]!=0)})
    return metrics


def rate(values):
    x=np.asarray(values,dtype=float);n=len(x);p=x.mean(0);z=stats.norm.ppf(.975)
    mid=(p+z*z/(2*n))/(1+z*z/n);half=z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))/(1+z*z/n)
    return {'estimate':p,'n':n,'MCSE':np.sqrt(p*(1-p)/n),'Wilson95_low':mid-half,'Wilson95_high':mid+half}


def summarize(cell):
    rows=cell['replicates'];out={k:v for k,v in cell.items() if k!='replicates'}
    binary=('cover95','lower_cover','simultaneous_lower_cover','bound_reject','p05_reject','component_FWER',
            'Holm_family_FWER','joint_false_positive','endpoint_gate','family_rejections','joint_statistical_success')
    for key in binary:out[key]=rate([r[key] for r in rows])
    for key in ('CI95_width','lower_gap','point','truth','contrast_variances','primary_utility_contrast_covariance',
                'nonzero_mirror_averaged_primary_contrast_fraction'):
        out[key+'_mean']=np.mean([r[key] for r in rows],axis=0)
    out['family_gate']=[]
    for lo,hi in ((0,8),(8,16),(16,18),(18,20)):
        out['family_gate'].append(rate([all(r['endpoint_gate'][lo:hi]) for r in rows]))
    points=np.array([r['point'] for r in rows]);a,b=points[:,0],points[:,16]
    out['across_replicate_primary_utility_estimate_correlation']=float(np.corrcoef(a,b)[0,1]) if a.std() and b.std() else None
    return out


def execute(stage):
    source=frozen();design=load_design();outputs=[]
    for name,case,method,R,B,K in cells(stage):
        target=HERE/'results/checkpoints'/f'{stage}__{name}__{method}.json.gz'
        spec={'data_kind':'HYPOTHETICAL_NOT_OBSERVED_NPS','stage':stage,'name':name,'case':case,
              'method':method,'R':R,'B':B,'synthetic_block_count':K,'source_freeze_sha256':source,'master_seed':SEED}
        t=time.monotonic()
        cell=read(target) if target.exists() else {**spec,'replicates':[],'elapsed_seconds':0.}
        for key,value in spec.items():
            if cell[key]!=value:raise ValueError('Checkpoint configuration mismatch: '+key)
        if [r['replicate'] for r in cell['replicates']]!=list(range(len(cell['replicates']))):raise ValueError('Noncontiguous checkpoint')
        d=synthetic_design(K) if K else design
        elapsed=cell['elapsed_seconds']
        for rep in range(len(cell['replicates']),R):
            cell['replicates'].append(one(stage,name,case,method,rep,B,d))
            if (rep+1)%10==0 or rep+1==R:
                cell['elapsed_seconds']=elapsed+time.monotonic()-t
                save(target,cell,True)
        outputs.append(summarize(cell))
        print(f'{stage} {name} {method}: {len(cell["replicates"])}/{R}, {cell["elapsed_seconds"]:.1f}s',flush=True)
    save(HERE/'results'/f'{stage.upper()}_SUMMARY.json',outputs)
    return outputs


def manifest():
    files=sorted((HERE/'results/checkpoints').glob('*.json.gz'))
    plan=read(HERE/'SIMULATION_PLAN.json');expected=[]
    for stage in ('coverage','precision','power','sample_size'):
        for name,case,method,R,B,K in cells(stage):
            p=HERE/'results/checkpoints'/f'{stage}__{name}__{method}.json.gz'
            expected.append({'name':p.name,'expected_replicates':R,'completed':len(read(p)['replicates']) if p.exists() else 0})
    result={'data_kind':'HYPOTHETICAL_NOT_OBSERVED_NPS','status':'COMPLETE_BOUNDED' if all(x['completed']==x['expected_replicates'] for x in expected) else 'INCOMPLETE',
            'source_freeze_sha256':frozen(),'master_seed':SEED,'plan':plan,'cells':expected,
            'checkpoint_sha256':{p.name:digest(p) for p in files},
            'total_outer_method_replicates':sum(x['completed'] for x in expected),
            'python':platform.python_version(),'platform':platform.platform(),'numpy':np.__version__,'scipy':__import__('scipy').__version__,
            'thread_environment':{key:os.environ[key] for key in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','VECLIB_MAXIMUM_THREADS')},
            'process_peak_RSS_bytes':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*(1 if platform.system()=='Darwin' else 1024),
            'checkpoint_elapsed_sum_seconds':sum(read(p)['elapsed_seconds'] for p in files),
            'actual_model_calls':0,'trained_probes':0,'activations_collected':0,'human_judgments_created':0,'A2_adopted':False}
    save(HERE/'results/RUN_MANIFEST.json',result);return result


def main(default_stage=None):
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--stage',choices=['coverage','precision','power','sample_size','all'],default=default_stage or 'all')
    args=parser.parse_args()
    stages=('coverage','precision','power','sample_size') if args.stage=='all' else (args.stage,)
    for stage in stages:execute(stage)
    print(json.dumps({'status':manifest()['status']},indent=2))


if __name__=='__main__':main()
