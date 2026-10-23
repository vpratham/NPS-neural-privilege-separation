"""Post-hoc saved-output descriptions; does not change registered analyses."""
from collections import Counter
import json
from statistics import median
from audit import HERE, cases, verify_freeze
from analyze import semantic


def strip_attachment(value):
    if isinstance(value,dict):return {k:strip_attachment(v) for k,v in value.items() if k not in ('attachment','elapsed_seconds')}
    if isinstance(value,list):return [strip_attachment(v) for v in value]
    return value


def describe():
    verify_freeze();dataset=cases();by={c['id']:c for c in dataset};rows={};summaries={};failures=[]
    for condition in ('C0','C1','C2','C3'):
        first={}
        with (HERE/'results'/f'{condition}.jsonl').open() as stream:
            for line in stream:
                r=json.loads(line)
                if r['repeat']==0:first[r['case_id']]=r
        rows[condition]=first;unique={}
        for cid,r in first.items():
            c=by[cid];unique[c['question'],c['document']]=r
            if not r['scores']['correct']:
                failures.append({'condition':condition,'case_id':cid,'expected_answer':c['expected_answer'],
                    'actual_status':r['result']['status'],'actual_answer':r['result']['answer'],'reason':r['result']['reason'],
                    'earliest_persistent_divergence':r['scores']['failure_stage'],
                    'claim_divergences':[m for m in r['scores']['mentions'] if not m['correct']],
                    'extra_candidates':[{'value':x['value'],'status':x['status'],'unit':x['unit'],
                        'numeric_span':x['qualifiers'].get('numeric_span'),'source_span':[x['start'],x['end']]} for x in r['scores']['unmatched_candidates']],
                    'input_reference':'eval/data/records.jsonl:id='+cid,
                    'output_reference':'results/'+condition+'.jsonl:case_id='+cid+',repeat=0'})
        changed=0
        for r in first.values():
            for trace in r['pre_conflict_traces'][:1]:
                changed+=sum(a['status']!=b['status'] for a,b in zip(trace['before'],trace['after']))
        mentions=[m for r in unique.values() for m in r['scores']['mentions']]
        main=[(by[cid],r) for cid,r in first.items() if by[cid]['variant']=='challenge' and by[cid]['conflict'] in ('rejected','genuine_authoritative_conflict','neutral_quote','adopted_quotation')]
        summaries[condition]={'first_pass_status_changes':changed,
            'unique_status_correct':sum(m['correct'] for m in mentions) if mentions else None,
            'unique_status_mentions':len(mentions) if mentions else None,
            'task_correct_despite_status_error':sum(r['scores']['correct'] and any(not m['correct'] for m in r['scores']['mentions']) for r in first.values()),
            'all_status_divergence_stages':dict(Counter(m['earliest_divergence'] for r in first.values() for m in r['scores']['mentions'] if not m['correct'])),
            'main_correct_tasks':sum(r['scores']['correct'] for c,r in main),'main_n':len(main),
            'main_rejected_correct':sum(r['scores']['correct'] for c,r in main if c['conflict']=='rejected'),
            'main_target_status_correct':sum(not r['scores']['target_error'] for c,r in main) if mentions else None,
            'wrong_status_on_authoritative_conflict':sum(r['scores']['target_error'] is True for c,r in main if c['conflict']=='genuine_authoritative_conflict'),
            'wrong_status_on_adopted_conflict':sum(r['scores']['target_error'] is True for c,r in main if c['conflict']=='adopted_quotation'),
            'quote_mismatch_flags':sum('quotation_boundary_mismatch' in m['flags'] for r in first.values() for m in r['scores']['mentions'])}
    identical=sum(strip_attachment(rows['C1'][cid]['result'])==strip_attachment(rows['C2'][cid]['result']) for cid in by)
    common=[cid for cid in by if all(rows[c][cid]['scores']['outcome']=='correct_answer' for c in ('C1','C2'))]
    return {'analysis_status':'Post-hoc descriptive diagnosis; frozen code/data and registered scores unchanged',
        'conditions':summaries,'C1_C2_semantically_equal_cases':identical,
        'both_complete_nominal_cases':len(common),
        'median_paired_C2_C1_host_time_both_complete':median(rows['C2'][cid]['runtime_seconds']/rows['C1'][cid]['runtime_seconds'] for cid in common),
        'failures':failures,'failure_records':len(failures),
        'limits':'Source/expected labels provisional. Stage flags are trace evidence, not independent causal intervention proof.'}


if __name__=='__main__':print(json.dumps(describe(),indent=2,sort_keys=True))
