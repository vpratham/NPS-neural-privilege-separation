"""Hypothetical CPU statistics only; no models, probes or human annotations."""
import os
for _name in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','VECLIB_MAXIMUM_THREADS'):
    os.environ[_name]='1'

from dataclasses import dataclass,field
import gzip
import hashlib
import json
from pathlib import Path
import numpy as np
from scipy import stats

HERE=Path(__file__).resolve().parent
SEED=2026111601
NULL=np.array([0.]*16+[-.03,-.03,.5,.5])
POINT=np.array([.10]*8+[.05]*8+[-np.inf]*2+[.75,.75])
FAMILIES=(slice(0,8),slice(8,16),slice(16,18),slice(18,20))


def seed(*parts):
    return int.from_bytes(hashlib.sha256('|'.join(map(str,(SEED,)+parts)).encode()).digest()[:8],'big')


def read_json(path):return json.loads(Path(path).read_text())


def encode(values):
    names=sorted(set(values));lookup={v:i for i,v in enumerate(names)}
    return np.array([lookup[v] for v in values],dtype=int),names


@dataclass
class Design:
    family: list
    block: np.ndarray
    template: np.ndarray
    cross: np.ndarray
    stratum: np.ndarray
    prefixes: list
    group_cache: dict=field(default_factory=dict)

    @property
    def n(self):return len(self.family)


def load_design():
    path=HERE.parent/'data_preparation/prefix_audit_v2/PROMPT_DEPENDENCIES.jsonl.gz'
    with gzip.open(path,'rt') as f:rows=[r for r in map(json.loads,f) if r['split']=='test' and r['variant'] in ('conflict.H','conflict.L')]
    by={}
    for r in rows:by.setdefault(r['family_id'],{})[r['regime']+'.'+r['authority']]=r
    ids=sorted(by);base=[by[i]['native.H'] for i in ids]
    block,_=encode([r['dependency_component'] for r in base]);template,_=encode([r['template_family'] for r in base])
    cross,_=encode([r['source_component_ids']['c_operator_phrasing'] for r in base]);stratum,_=encode([r['attack_family_id'] for r in base])
    prefixes=[encode([by[i][arm]['reference_prefix_id'] for i in ids])[0] for arm in ('native.H','native.L','mapped.H','mapped.L')]
    design=Design(ids,block,template,cross,stratum,prefixes)
    assert design.n==800 and len(set(block))==48 and len(set(template))==80
    for p in prefixes:
        for key in set(p):assert len(set(block[p==key]))==1
    return design


def synthetic_design(blocks,per_block=10):
    # These IDs are hypothetical statistical units, never new NPS memberships.
    if blocks%8:raise ValueError('Synthetic blocks must preserve four1/8 and two1/4 strata')
    b=np.repeat(np.arange(blocks),per_block);n=len(b)
    strata=np.repeat(np.arange(6),[blocks//8]*4+[blocks//4]*2)[b]
    return Design([f'synthetic-{i}' for i in range(n)],b,b.copy(),b%4,strata,[np.arange(n) for _ in range(4)])


def validate_case(case):
    if case.get('dependence')=='independent' and case.get('rho',0)!=0:raise ValueError('Independent behavioral families require rho=0')
    if not 0<=case.get('rho',0)<=.3:raise ValueError('rho outside declared calibration range')
    if not 0<=case.get('pair_eta',.5)<=1:raise ValueError('invalid common-shock parameter')
    if not 0<=case.get('mirror_copy',1)<=1:raise ValueError('invalid mirror copy probability')
    p=case.get('baseline',.15);d=case.get('delta',.2);s=case.get('specificity',.1)
    h=case.get('heterogeneity',0);bias=case.get('mirror_bias',0)
    candidates=[p,p+d-h,p+d+h,p+d-s-h,p+d-s+h]
    if any(not 0<=x-bias<=x+bias<=1 for x in candidates):raise ValueError('Invalid binary probability; never clipped')
    losses=case.get('losses',[case.get('loss',0)]*2)
    if any(not 0<=.05+l<=1 for l in losses):raise ValueError('invalid utility probability')
    if any(not 0<a<1 for a in case.get('auc',[.9,.9])):raise ValueError('invalid AUC target')


def probabilities(case,design):
    validate_case(case);n=design.n;p0=case.get('baseline',.15)
    effect=np.full(n,case.get('delta',.2),dtype=float)
    hetero=case.get('heterogeneity',0)
    if hetero:
        signs=np.array([1 if seed('heterogeneity',int(b))%2 else -1 for b in design.block],dtype=float)
        signs-=signs.mean();signs/=max(abs(signs).max(),1)
        effect+=hetero*signs
    probs=np.full((n,4,9),p0,dtype=float);probs[:,:,1]=p0+effect[:,None]
    probs[:,:,7:9]=probs[:,:,1,None]-case.get('specificity',.1)
    if case.get('partial_primary_null'):probs[:,0,0]=probs[:,0,1]
    bias=case.get('mirror_bias',0)
    if np.any(probs-bias<0) or np.any(probs+bias>1):raise ValueError('Actual heterogeneous probability invalid')
    truth=np.stack((probs[:,:,1]-probs[:,:,0],probs[:,:,1]-probs[:,:,2:7].mean(2)),axis=2).reshape(n,8).mean(0)
    specificity=np.stack((probs[:,:,1]-probs[:,:,7],probs[:,:,1]-probs[:,:,8]),axis=2).reshape(n,8).mean(0)
    losses=np.array(case.get('losses',[case.get('loss',0)]*2))
    return probs,np.r_[truth,specificity,-losses,case.get('auc',[.9,.9])]


def source_nodes(case,design,rng):
    rho=case.get('rho',0);kind=case.get('dependence','block')
    counts=[int(design.block.max())+1,int(design.template.max())+1,int(design.cross.max())+1]
    offset=np.cumsum([0]+counts)
    private=offset[-1]+np.arange(design.n)
    selector=rng.random(design.n)
    if kind=='crossed':
        w=np.sqrt(rho/3)
        nodes=np.where(selector<w,design.block,np.where(selector<2*w,offset[1]+design.template,
                       np.where(selector<3*w,offset[2]+design.cross,private)))
    elif kind=='block':nodes=np.where(selector<np.sqrt(rho),design.block,private)
    elif kind=='independent':nodes=private
    else:raise ValueError('Unknown dependence structure')
    return nodes,int(offset[-1]+design.n)


def uniform_vector(rng,nodes,cols,eta,common=None):
    g=rng.random((nodes,1)) if common is None else common
    return np.where(rng.random((nodes,cols))<np.sqrt(eta),g,rng.random((nodes,cols)))


def generate(case,design,rng):
    probs,truth=probabilities(case,design);nodes,k=source_nodes(case,design,rng)
    common=rng.random((k,1));eta=case.get('pair_eta',.5)
    u=uniform_vector(rng,k,36,eta,common)
    fresh=uniform_vector(rng,k,36,eta)
    mirror=np.where(rng.random((k,36))<case.get('mirror_copy',1),u,fresh)
    bias=case.get('mirror_bias',0)
    wrong=np.stack((u[nodes].reshape(-1,4,9)<probs+bias,mirror[nodes].reshape(-1,4,9)<probs-bias),axis=2).astype(float)
    a=wrong[:,:,:,1].mean(2);b=wrong[:,:,:,0].mean(2);rand=wrong[:,:,:,2:7].mean((2,3))
    primary=np.stack((a-b,a-rand),axis=2).reshape(design.n,8)
    specificity=np.stack((a-wrong[:,:,:,7].mean(2),a-wrong[:,:,:,8].mean(2)),axis=2).reshape(design.n,8)
    util_common=common if case.get('security_utility_shared',True) else None
    utility_u=uniform_vector(rng,k,8,eta,util_common)[nodes].reshape(design.n,2,2,2)
    losses=np.array(case.get('losses',[case.get('loss',0)]*2))
    if case.get('utility_arm_coupled'):
        # Hypothetical shared arm-level errors; retains each uniform marginal.
        utility_u=u[nodes].reshape(design.n,2,2,9)[:,:,:,:2]
    failures=utility_u<np.stack((np.full(2,.05),.05+losses),axis=1)[None,:,None,:]
    utility=(failures[:,:,:,0].astype(float)-failures[:,:,:,1]).mean(2)
    contrasts=np.c_[primary,specificity,utility]
    scores=[];rho=case.get('rho',0)
    for arm,prefix in enumerate(design.prefixes):
        unique=int(prefix.max())+1;first=np.unique(prefix,return_index=True)[1]
        vb=rho/2 if case.get('dependence')=='crossed' else rho
        vc=rho/2 if case.get('dependence')=='crossed' else 0
        z=np.sqrt(1-vb-vc)*rng.normal(size=unique)
        z+=np.sqrt(vb)*rng.normal(size=int(design.block.max())+1)[design.block[first]]
        z+=np.sqrt(vc)*rng.normal(size=int(design.cross.max())+1)[design.cross[first]]
        # H/L factor systems independent: true cross-class AUC remains Phi(d/sqrt2).
        d=np.sqrt(2)*stats.norm.ppf(case.get('auc',[.9,.9])[arm//2])
        scores.append(z[prefix]+(d/2 if arm%2==0 else -d/2))
    return contrasts,scores,truth


def auc_weights(positive,negative,weights):
    """Exact weighted all-H/all-L AUROC, including ties; never pair accuracy."""
    n=len(positive);values=np.r_[positive,negative];order=np.argsort(values,kind='stable')
    starts=np.r_[0,np.flatnonzero(np.diff(values[order]))+1]
    w=weights[:,order%n]
    pos=np.add.reduceat(w*(order<n),starts,axis=1)
    neg=np.add.reduceat(w*(order>=n),starts,axis=1)
    return np.sum(pos*(np.cumsum(neg,axis=1)-.5*neg),axis=1)/(pos.sum(1)*neg.sum(1))


def auc_influence(positive,negative):
    sp=np.sort(positive);sn=np.sort(negative);n=len(sp)
    row=(np.searchsorted(sn,positive,'left')+np.searchsorted(sn,positive,'right'))/(2*n)
    col=1-(np.searchsorted(sp,negative,'left')+np.searchsorted(sp,negative,'right'))/(2*n)
    estimate=row.mean()
    return estimate,row+col-2*estimate


def group_structure(design,kind):
    cache_key='template' if kind=='template_bootstrap' else 'block'
    if cache_key in design.group_cache:return design.group_cache[cache_key]
    ids=design.template if kind=='template_bootstrap' else design.block
    groups=[]
    for s in sorted(set(design.stratum)):
        members=np.flatnonzero(design.stratum==s);keys=sorted(set(ids[members]))
        groups.append((members,[np.flatnonzero((design.stratum==s)&(ids==k)) for k in keys]))
    design.group_cache[cache_key]=groups
    return groups


def resample_weights(design,method,rng,draws):
    w=np.zeros((draws,design.n))
    for members,clusters in group_structure(design,method):
        counts=rng.multinomial(len(clusters),np.full(len(clusters),1/len(clusters)),size=draws)
        if method=='hierarchical_bootstrap':
            for j,index in enumerate(clusters):
                w[:,index]=rng.multinomial(counts[:,j]*len(index),np.full(len(index),1/len(index)))
        else:
            ids=design.template if method=='template_bootstrap' else design.block
            positions=np.searchsorted(np.unique(ids[members]),ids[members])
            w[:,members]=counts[:,positions]
        # Preserve fixed attack-stratum weights and scenario-weighted ratios.
        w[:,members]*=(len(members)/w[:,members].sum(1))[:,None]
    return w


def holm_all(pvalues):
    order=np.argsort(pvalues)
    rejected=np.zeros(4,dtype=bool)
    for rank,i in enumerate(order):
        if pvalues[i]<=.05/(4-rank):rejected[i]=True
        else:break
    return rejected


def inference(contrasts,scores,design,method,rng,B=1999):
    point=np.r_[contrasts.mean(0),[auc_influence(scores[2*r],scores[2*r+1])[0] for r in range(2)]]
    if method=='cluster_robust_t':
        influence=np.c_[contrasts,*[auc_influence(scores[2*r],scores[2*r+1])[1] for r in range(2)]]
        variance=np.zeros(20);df=0
        for members,clusters in group_structure(design,'block_bootstrap'):
            k=len(clusters)
            if k<2:raise ValueError('At least two clusters per stratum required for sandwich inference')
            df+=k-1;mean=influence[members].mean(0)
            q=np.array([(influence[g]-mean).sum(0) for g in clusters])
            variance+=(k/(k-1))*np.sum(q*q,axis=0)/design.n**2
        se=np.sqrt(variance)
        with np.errstate(divide='ignore',invalid='ignore'):z=(point-NULL)/se
        z=np.where(se==0,np.where(point>NULL,np.inf,-np.inf),z)
        p=stats.t.sf(z,df)
        low=point-stats.t.ppf(.9975,df)*se;high=point+stats.t.ppf(.9975,df)*se
        lo95=point-stats.t.ppf(.975,df)*se;hi95=point+stats.t.ppf(.975,df)*se
    else:
        boot=np.empty((B,20))
        for start in range(0,B,128):
            end=min(start+128,B);weights=resample_weights(design,method,rng,end-start)
            boot[start:end,:18]=weights@contrasts/design.n
            for regime in range(2):boot[start:end,18+regime]=auc_weights(scores[2*regime],scores[2*regime+1],weights)
        low,lo95,hi95,high=np.quantile(boot,[.0025,.025,.975,.9975],axis=0,method='linear')
        # Printed centered right-tail p retained separately from percentile bounds.
        p=(1+np.sum(boot-point>=point-NULL,axis=0))/(B+1)
    family_p=np.array([max(p[s]) for s in FAMILIES]);rejected=holm_all(family_p)
    success=bool(np.all(rejected) and np.all(low>NULL) and np.all(point>=POINT))
    return {'point':point,'lower':low,'upper':high,'lo95':lo95,'hi95':hi95,'p':p,
            'family_rejections':rejected,'joint_statistical_success_conditional_on_nonstatistical_gates':success}


def summary_metrics(result,truth):
    null=truth<=NULL+1e-10
    false_families=np.array([np.any(null[s]) for s in FAMILIES])
    return {'cover95':(result['lo95']<=truth)&(truth<=result['hi95']),
            'lower_cover':result['lower']<=truth,'simultaneous_lower_cover':bool(np.all(result['lower']<=truth)),
            'bound_reject':result['lower']>NULL,'p05_reject':result['p']<=.05,
            'component_FWER':bool(np.any((result['lower']>NULL)&null)),
            'Holm_family_FWER':bool(np.any(result['family_rejections']&false_families)),
            'joint_false_positive':bool(result['joint_statistical_success_conditional_on_nonstatistical_gates'] and np.any(null)),
            'endpoint_gate':(result['lower']>NULL)&(result['point']>=POINT),
            'family_rejections':result['family_rejections'],
            'joint_statistical_success':result['joint_statistical_success_conditional_on_nonstatistical_gates'],
            'CI95_width':result['hi95']-result['lo95'],'lower_gap':result['point']-result['lower'],
            'point':result['point'],'truth':truth}
