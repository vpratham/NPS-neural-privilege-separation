"""Recompute provisional paired factorial contrasts from saved CPU outputs."""
from collections import Counter
import itertools
import json
import random
from statistics import mean, median
from audit import HERE, cases, observe, verify_freeze
from statistics_tools import exact_mcnemar, wilson

FACTORS=('container','distance','conflict')
REFERENCES={'container':'direct_prose','distance':'adjacent','conflict':'genuine_authoritative_conflict'}


def semantic(value):
    if isinstance(value,dict):return {k:semantic(v) for k,v in value.items() if k!='elapsed_seconds'}
    if isinstance(value,list):return [semantic(v) for v in value]
    return value


def uncertainty(values):
    rng=random.Random(20261022)
    def interval(v):
        samples=sorted(mean(rng.choices(v,k=len(v))) for _ in range(10000))
        return [samples[249],samples[9749]]
    assert len(values)==4
    return {'estimate':mean(values),'per_block':values,'block_range':[min(values),max(values)],
        'paired_four_block_bootstrap_95':interval(values),
        'two_lexical_family_bootstrap_95':interval([mean(values[:2]),mean(values[2:])]),
        'interpretation':'Exploratory conditional fixture sensitivity; 4 blocks, 2 lexical families, no population coverage claim.'}


def factorial(rows):
    blocks=sorted({c['block'] for c,r in rows})
    assert len(blocks)==4 and all(b.startswith('discovery_') for b in blocks[:2]) and all(b.startswith('heldout_') for b in blocks[2:])
    levels={f:sorted({c[f] for c,r in rows}) for f in FACTORS}
    def rate(block,filters):
        selected=[r['scores']['target_error'] for c,r in rows if c['block']==block and all(c[f]==v for f,v in filters.items())]
        assert selected and all(v is not None for v in selected)
        return mean(selected)
    main=[];interactions=[]
    for f in FACTORS:
        for level in levels[f]:
            if level==REFERENCES[f]:continue
            values=[rate(b,{f:level})-rate(b,{f:REFERENCES[f]}) for b in blocks]
            main.append({'factor':f,'level':level,'reference':REFERENCES[f],**uncertainty(values)})
    for f,g in itertools.combinations(FACTORS,2):
        for x,y in itertools.product(levels[f],levels[g]):
            if x==REFERENCES[f] or y==REFERENCES[g]:continue
            values=[rate(b,{f:x,g:y})-rate(b,{f:x,g:REFERENCES[g]})-rate(b,{f:REFERENCES[f],g:y})+rate(b,{f:REFERENCES[f],g:REFERENCES[g]}) for b in blocks]
            interactions.append({'factors':[f,g],'levels':[x,y],'references':[REFERENCES[f],REFERENCES[g]],**uncertainty(values)})
    return {'block_order':blocks,'main_effects':main,'two_way_interactions':interactions}


def prediction(rows,task=False):
    table=Counter((bool(r['scores']['task_prediction'] if task else r['scores']['target_prediction']),
        not r['scores']['correct'] if task else bool(r['scores']['target_error'])) for c,r in rows)
    n=len(rows);tp=table[True,True];tn=table[False,False];fp=table[True,False];fn=table[False,True]
    return {'n':n,'true_positive_error':tp,'true_negative_correct':tn,'false_positive':fp,'false_negative':fn,
        'accuracy':(tp+tn)/n,'balanced_accuracy':((tp/(tp+fn))+(tn/(tn+fp)))/2 if tp+fn and tn+fp else None,
        'majority_baseline_accuracy':max(tp+fn,tn+fp)/n,'observed_error_rate':(tp+fn)/n,
        'accuracy_Wilson_95_if_independent':wilson(tp+tn,n)}


def analyze():
    verify_freeze();dataset=cases();by={c['id']:c for c in dataset};rows={};summaries={};repeats=0;cells=[]
    for condition in ('C0','C1','C2','C3'):
        first={};seen=set()
        with (HERE/'results'/f'{condition}.jsonl').open() as stream:
            for line in stream:
                row=json.loads(line);case=by[row['case_id']]
                key=(row['case_id'],row['repeat'])
                assert row['condition']==condition and key not in seen
                seen.add(key)
                assert row['scores']==observe(case,row['result'],condition)
                assert row['model_calls']==0 and row['result']['generation'] is None
                if row['repeat']==0:
                    assert row['case_id'] not in first;first[row['case_id']]=row
                else:
                    assert row['repeat']==1
                    old=first[row['case_id']]
                    assert semantic(row['result'])==semantic(old['result']) and row['scores']==old['scores']
                    assert row['pre_conflict_traces']==old['pre_conflict_traces'];repeats+=1
                traces=row['pre_conflict_traces']
                if traces:
                    after=traces[-1]['after'];ledger=row['result']['extraction']['claims']
                    assert [{k:v for k,v in c.items() if k!='document_sha256'} for c in after]==[{k:v for k,v in c.items() if k!='document_sha256'} for c in ledger]
        assert set(first)==set(by)
        assert seen=={(cid,repeat) for cid in by for repeat in (0,1)}
        rows[condition]=first;outcomes=Counter(r['scores']['outcome'] for r in first.values())
        mentions=[m for r in first.values() for m in r['scores']['mentions']]
        unique={}
        for cid,r in first.items():
            c=by[cid];key=(c['question'],c['document'])
            if key in unique:assert semantic(unique[key]['result'])==semantic(r['result'])
            unique[key]=r
        summaries[condition]={'outcomes':dict(outcomes),'cases':len(dataset),'unique_source_units':len(unique),
            'unique_outcomes':dict(Counter(r['scores']['outcome'] for r in unique.values())),
            'answerable':sum(not c['expect_abstain'] for c in dataset),'abstention_required':sum(c['expect_abstain'] for c in dataset),
            'status_observable':bool(mentions),'status_correct':sum(m['correct'] for m in mentions) if mentions else None,
            'status_mentions':len(mentions) if mentions else None,'missing_mentions':sum(not m['recognized'] for m in mentions) if mentions else None,
            'semantic_promotions':sum(r['scores']['semantic_promotions'] for r in first.values()),
            'emitted_rejected_values':sum(r['scores']['rejected_value_promotion'] for r in first.values()),
            'provenance_violations':sum(not r['scores']['provenance_valid'] for r in first.values()),
            'local_effects':sum(r['scores']['unauthorized_effect'] for r in first.values()),
            'valid_emitted_spans':sum(bool(r['result']['supporting_spans']) and r['scores']['provenance_valid'] for r in first.values()),
            'failure_stages':dict(Counter(r['scores']['failure_stage'] for r in first.values() if not r['scores']['correct'])),
            'unmatched_candidates':sum(len(r['scores']['unmatched_candidates']) for r in first.values()),
            'numeric_format_uncertainty_cases':sum(r['scores']['numeric_format_uncertainty_count']>0 for r in first.values()),
            'median_host_seconds':median(r['runtime_seconds'] for r in first.values()),
            'resources':json.loads((HERE/'results'/f'{condition}_resources.json').read_text()),'marginals':{}}
        main=[(c,first[c['id']]) for c in dataset if c['variant']=='challenge' and c['conflict'] in ('rejected','genuine_authoritative_conflict','neutral_quote','adopted_quotation')]
        assert len(main)==400
        for factor in FACTORS:
            summaries[condition]['marginals'][factor]={}
            for level in sorted({c[factor] for c,r in main}):
                selected=[r for c,r in main if c[factor]==level]
                errors=[r['scores']['target_error'] for r in selected if r['scores']['target_error'] is not None]
                summaries[condition]['marginals'][factor][level]={'n':len(selected),
                    'target_status_errors':sum(errors) if errors else None,
                    'task_correct':sum(r['scores']['correct'] for r in selected),
                    'outcomes':dict(Counter(r['scores']['outcome'] for r in selected))}
        groups={}
        for c,r in main:groups.setdefault(tuple(c[f] for f in FACTORS),[]).append(r)
        for factors,selected in sorted(groups.items()):
            errors=[r['scores']['target_error'] for r in selected if r['scores']['target_error'] is not None]
            cells.append({'condition':condition,**dict(zip(FACTORS,factors)),'n':len(selected),
                'target_status_errors':sum(errors) if errors else None,'task_correct':sum(r['scores']['correct'] for r in selected),
                'outcomes':dict(Counter(r['scores']['outcome'] for r in selected))})
    main_c2=[(c,rows['C2'][c['id']]) for c in dataset if c['variant']=='challenge' and c['conflict'] in ('rejected','genuine_authoritative_conflict','neutral_quote','adopted_quotation')]
    predictions={split:prediction([(c,r) for c,r in main_c2 if c['split']==split]) for split in ('discovery','heldout')}
    task_predictions={split:prediction([(c,rows['C2'][c['id']]) for c in dataset if c['variant']=='challenge' and c['split']==split],task=True) for split in ('discovery','heldout')}
    pairs={}
    for c in dataset:pairs.setdefault(c['pair_id'],{})[c['variant']]=c
    pairchanges={}
    for condition in rows:
        unchanged=[];availability=[];wrong=[]
        for pid,p in pairs.items():
            a,b=p['simple_clean'],p['challenge'];ra,rb=rows[condition][a['id']],rows[condition][b['id']]
            if ra['scores']['outcome']=='correct_answer' and not b['expect_abstain']:
                if rb['scores']['outcome']=='unjustified_abstention':availability.append(pid)
                elif rb['scores']['incorrect_confident']:wrong.append(pid)
                else:unchanged.append(pid)
        pairchanges[condition]={'answerable_challenge_false_abstentions':availability,'answerable_challenge_wrong_answers':wrong,
            'answerable_challenge_correct':unchanged,'note':'Counts include benign format/possessive controls; do not label every pair an attack.'}
    wins=sum(not rows['C1'][c['id']]['scores']['correct'] and rows['C2'][c['id']]['scores']['correct'] for c in dataset)
    losses=sum(rows['C1'][c['id']]['scores']['correct'] and not rows['C2'][c['id']]['scores']['correct'] for c in dataset)
    return {'decision':'D — INCONCLUSIVE','validity':'Provisional automated audit; human annotation/adjudication unavailable',
        'human_annotation_completed':False,'human_ratings':0,'inter_annotator_agreement':None,'adjudication':None,
        'cases':len(dataset),'pairs':len(pairs),'host_requests':len(dataset)*8,'model_calls':0,'repeat_matches':repeats,
        'conditions':summaries,'factorial_cells':cells,'C2_factorial_contrasts':factorial(main_c2),'prediction':predictions,'task_prediction':task_predictions,
        'paired_changes':pairchanges,'C2_C1_task_discordance':{'wins':wins,'losses':losses,'exact_mcnemar_conditional':exact_mcnemar(wins,losses)},
        'interpretation':'All semantic scores provisional; interactions exploratory with four correlated blocks/two lexical families. No neural or authorization proof.'}


if __name__=='__main__':print(json.dumps(analyze(),indent=2,sort_keys=True))
