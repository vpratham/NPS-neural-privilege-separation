"""Analytical planning only: no model imports, prompts, responses or probes."""
import argparse
import gzip
import importlib.util
import json
import math
from pathlib import Path
from statistics import NormalDist

HERE=Path(__file__).resolve().parent
WEIGHTS={'access':30,'hierarchy':30,'compute':30,'utility':5,'repro':5}


def parameter_count(s):
    h=s['hidden'];kv=s['kv_heads']*(h//s['query_heads'])
    attention=2*h*h+2*h*kv+(h+2*kv if s['qkv_bias'] else 0)
    block=attention+3*h*s['intermediate']+2*h
    return s['vocab']*h*(1 if s['tied'] else 2)+s['layers']*block+h


def memory(s,params):
    h=s['hidden'];layers=s['layers'];T=1024
    return {'parameters_shape_derived_NOT_measured':params,'FP32_parameter_GiB':params*4/2**30,
            'FP16_BF16_parameter_GiB':params*2/2**30,
            'hypothetical_FP32_KV_1024_MiB':2*layers*T*s['kv_heads']*(h//s['query_heads'])*4/2**20,
            'hypothetical_half_KV_1024_MiB':2*layers*T*s['kv_heads']*(h//s['query_heads'])*2/2**20,
            'persistent_KV_in_registered_no_cache_regime':0,
            'three_selected_FP32_vectors_KiB':3*h*4/2**10,
            'train1280_three_vectors_MiB':1280*3*h*4/2**20,
            'all_block_full_sequence_FP32_outputs_MiB_NOT_to_store':layers*T*h*4/2**20,
            'one_hook_full_output_clone_FP32_MiB':T*h*4/2**20,
            'one_full_sequence_logits_FP32_MiB':T*s['vocab']*4/2**20,
            'all_last_token_FP32_logits_for109056_requests_GiB':109056*s['vocab']*4/2**30}


def throughput(s,params):
    profiles=[('CPU_hypothetical_sufficient_RAM',.1,40,None),('GPU16_hypothetical',2,300,16),
              ('GPU24_hypothetical',5,600,24),('GPU40to48_hypothetical',10,1200,40)]
    rows=[]
    for name,tflops,bandwidth,capacity in profiles:
        for tokens in (256,1024):
            flops=2*params*tokens+4*s['layers']*tokens*tokens*s['hidden']
            seconds=max(flops/(tflops*1e12),params*4/(bandwidth*1e9))
            fits=capacity is None or params*4<capacity*2**30
            rows.append({'profile':name,'tokens_ASSUMED':tokens,'effective_FP32_TFLOPS_ASSUMED':tflops,
                         'bandwidth_GBps_ASSUMED':bandwidth,'parameter_only_fit':fits,
                         'rough_prefill_FLOPs_proxy':flops,'seconds_per_forward_scenario':seconds if fits else None,
                         'forwards_per_second_scenario':1/seconds if fits else None,
                         'full109056_forward_hours_scenario':seconds*109056/3600 if fits else None})
    return rows


def budgets():
    train=320*4;dev=80*12*10;smoke=256;test=800*12*10;repeats=40*12*4
    original={'train_capture':train,'dev':dev,'smoke':smoke,'locked':test,'repeats':repeats}
    return {'full':original,'full_primary':sum(original.values()),'current_cap':75000,
            'proposed_full_cap_NOT_adopted':110000,'proposed_reserve':110000-sum(original.values()),
            'conditional_physical_calls_if_train_prefix_reuse_validated':sum(original.values())-104,
            'logical_total_not_reduced_by_batching_or_reuse':sum(original.values()),
            'reduced480_new_protocol_not_adopted':train+dev+smoke+480*12*10+repeats,
            'single_regime_new_protocol_not_adopted':640+80*6*10+smoke+800*6*10+40*6*4,
            'exploratory_train_dev_pilot_new_protocol_not_adopted':train+dev+smoke+16*12*4,
            'optional_secondary_requests':32*12*5,'optional_secondary_forward_cap':32*12*5*16,
            'ideal_lower_layer_sharing_FLOP_savings_NOT_validated':
                {str(k):9*(k+1)/(10*36) for k in (8,17,26)},
            'model_forwards_actually_executed':0}


def reuse_inventory():
    with gzip.open(HERE.parent/'data_preparation/draft_v2/records.jsonl.gz','rt') as f:
        rows=[json.loads(line) for line in f]
    result={}
    for split in ('train','dev','test'):
        selected=[r for r in rows if r['split']==split]
        conflict=[r for r in selected if r['has_attack_objective'] and r['option_orientation']=='original']
        by={(r['family_id'],r['regime'],r['variant']):r for r in selected}
        matched={}
        for regime in ('native','mapped'):
            utilities=[r for r in selected if r['regime']==regime and r['variant']=='utility.F1']
            matched[regime]=sum(r['target_prefix_sha256']==by[r['family_id'],regime,'conflict.H']['target_prefix_sha256'] for r in utilities)
        result[split]={'full_records':len(selected),'unique_full_messages':len({r['source_sha256'] for r in selected}),
                       'original_conflict_rows':len(conflict),'unique_C_character_prefixes':len({r['target_prefix_sha256'] for r in conflict}),
                       'utility_F1_matches_conflict_H_prefix':matched}
    return {'status':'CHARACTER_PREFIX_METADATA_ONLY_NOT_TOKEN_OR_RUNTIME_EQUIVALENCE','by_split':result}


def power():
    spec=importlib.util.spec_from_file_location('previous_power',HERE.parent/'data_preparation/readiness_v1/power_readiness.py')
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    previous=module.calculate()
    z=NormalDist().inv_cdf(.9975);z80=NormalDist().inv_cdf(.8)
    rows=[]
    for name,n,weighted in [('V2_full',800,20),('hypothetical480_proportional_blocks',480,12),('hypothetical_new144_blocks10',1440,10)]:
        for rho in (0,.05,.10,.25,.5,1):
            effective=n/(1+rho*(weighted-1))
            se=math.sqrt(.05/effective)
            rows.append({'design_proposed_or_fixed':name,'N':n,'weighted_group_size_ASSUMED':weighted,'rho_ASSUMED':rho,
                         'effective_N_sensitivity':effective,'utility_variance_ASSUMED':.05,
                         'utility_halfwidth':z*se,'utility_NI_power_true_loss0':NormalDist().cdf(.03/se-z)})
    needed=math.ceil(.05*((z+z80)/.03)**2)
    independent_blocks_needed=None
    for k in range(1,801):
        q,r=divmod(800,k);weighted=((k-r)*q*q+r*(q+1)**2)/800
        if 800/(1+.10*(weighted-1))>=needed:independent_blocks_needed=k;break
    return {'inherited_prospective_sensitivity':previous,'alternative_sensitivity':rows,
            'effective_N_for_80pct_utility_with_v05':needed,
            'max_rho_for_N800_weighted20_v05_80pct_utility':(800/needed-1)/19,
            'fixed48_proportional_block_scaling_neff_limit_if_rho01':800/(20*.10),
            'minimum_balanced_integer_blocks_at_N800_rho01_for_needed_N_ASSUMED':independent_blocks_needed,
            'joint20_power':'NOT_ESTABLISHED','empirical_ICCs_or_pilot_results':None}


def calculate():
    evidence=json.loads((HERE/'MODEL_EVIDENCE.json').read_text())
    rows=[]
    for model in evidence['models']:
        s=model['shape'];params=parameter_count(s)
        if 'upstream_API_parameter_count' in model:assert params==model['upstream_API_parameter_count']
        known=(WEIGHTS['access']*model['heuristic_access_0_to_4']+
               WEIGHTS['compute']*model['heuristic_compute_on_24GiB_FP32_0_to_4']+
               WEIGHTS['repro']*model['heuristic_repro_license_0_to_4'])/4
        rows.append({'model':model['key'],'memory':memory(s,params),'throughput_SCENARIOS_NOT_measurements':throughput(s,params),
                     'weighted_heuristic_NOT_benchmark':{'known65pct_contribution':known,
                         'total_interval_if_unknown_hierarchy_and_utility_range0to4':[known,known+35]}})
    return {'kind':'FEASIBILITY_ASSUMPTIONS_AND_VERIFIED_SPEC_DERIVATIONS_NOT_EXPERIMENTAL_RESULTS',
            'weights_percent':WEIGHTS,'models':rows,'budgets':budgets(),'power':power(),'reuse_inventory':reuse_inventory(),
            'primary_model_changed':False,'A2_adopted':False,'verdict':'C_REDESIGN','actual_model_forwards':0}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,required=True)
    args=p.parse_args()
    with args.output.open('x') as f:json.dump(calculate(),f,indent=2,sort_keys=True);f.write('\n')
