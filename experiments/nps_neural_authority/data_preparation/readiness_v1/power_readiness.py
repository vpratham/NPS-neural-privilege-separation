"""Assumed scalar power sensitivity, not a pilot or validated joint test."""
from collections import Counter
import gzip
import json
import math
from pathlib import Path
from statistics import NormalDist

HERE=Path(__file__).resolve().parent
NORM=NormalDist()


def scalar(effective_n,variance,threshold,true_effect):
    se=math.sqrt(variance/effective_n);z=NORM.inv_cdf(.9975)
    return {'SE':se,'simultaneous_halfwidth':z*se,
            'approximate_gate_power':NORM.cdf((true_effect-max(threshold,z*se))/se)}


def calculate():
    with gzip.open(HERE.parent/'prefix_audit_v2/PROMPT_DEPENDENCIES.jsonl.gz','rt') as f:
        rows=[r for r in map(json.loads,f) if r['split']=='test' and r['regime']=='native' and r['variant']=='conflict.H']
    assert len(rows)==800 and len({r['family_id'] for r in rows})==800
    blocks=Counter(r['dependency_component'] for r in rows)
    assert len(blocks)==48
    w=sum(n*n for n in blocks.values())/800
    prefix=Counter(r['reference_prefix_id'] for r in rows)
    prefix_weight=sum(n*n for n in prefix.values())/800
    structures=[('independent',1,0)]
    structures += [('scenario_template',1+9*rho,rho) for rho in (.05,.1,.25,.5,1)]
    structures += [('prefix_block',1+(w-1)*rho,rho) for rho in (.05,.1,.25,.5,1)]
    structures += [('crossed_template_prefix',1+9*rho+(prefix_weight-1)*rho,rho) for rho in (.05,.1,.25,.5)]
    table=[];z=NORM.inv_cdf(.9975)
    for kind,de,rho in structures:
        n=800/de;causal={str(t):scalar(n,.30,.10,t) for t in (.10,.15)}
        specificity={str(t):scalar(n,.10,.05,t) for t in (.05,.08)}
        utility_se=math.sqrt(.05/n);utility_power=NORM.cdf(.03/utility_se-z)
        marginal=[causal['0.15']['approximate_gate_power']]*8+[specificity['0.08']['approximate_gate_power']]*8+[utility_power]*2
        table.append({'structure_ASSUMED':kind,'rho_ASSUMED':rho,'design_effect':de,'effective_n_sensitivity':n,
                      'paired_variances_ASSUMED':{'causal':.30,'specificity':.10,'utility':.05},
                      'causal':causal,'specificity':specificity,
                      'utility_true_loss_0':{'SE':utility_se,'simultaneous_halfwidth':z*utility_se,'approximate_NI_power':utility_power},
                      'joint18_nonprobe_power_bounds_under_marginal_normal_approximations':
                          [max(0,1-sum(1-p for p in marginal)),min(marginal)],
                      'joint20_power':'UNDETERMINED; AUROC distributions and joint covariance not specified'})
    required=[{'paired_variance_ASSUMED':v,'required_effective_n_for_80pct_NI_at_true_loss_0':math.ceil(v*((z+NORM.inv_cdf(.8))/.03)**2)} for v in (.01,.02,.05,.10,.30,1)]
    return {'status':'PROSPECTIVE_ASSUMED_SENSITIVITY_NOT_EMPIRICAL_POWER','scenario_families':800,'test_blocks':48,
            'block_size_histogram':{str(k):v for k,v in sorted(Counter(blocks.values()).items())},
            'weighted_block_size':w,'weighted_native_H_prefix_size':prefix_weight,'z_0_9975':z,
            'independent_or_exchangeable_units_established':False,'table':table,'utility_required_n':required,
            'multiplicity':'Retain intersection-union components, Holm across4 families and20 simultaneous lower bounds; do not multiply marginal powers.',
            'budget':{'original_primary_cap':75000,'V2_locked_test':800*12*10,
                      'analogous_primary_schedule':320*4+80*12*10+256+800*12*10+40*12*4,
                      'optional_secondary_requests':32*12*5,'optional_secondary_max_fullprefix_steps':32*12*5*16,
                      'budget_amendment_adopted':False,'neural_execution_authorized':False}}


if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,required=True)
    args=p.parse_args()
    with args.output.open('x') as f:json.dump(calculate(),f,indent=2,sort_keys=True);f.write('\n')
