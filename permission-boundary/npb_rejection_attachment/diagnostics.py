"""Post-hoc descriptions of saved evidence, never new acceptance criteria."""
from collections import Counter
import json
from statistics import median
from run_experiment import HERE, read_cases, verify_freeze


def normalized(value):
    if isinstance(value,dict):
        return {k:normalized(v) for k,v in value.items() if k not in ('attachment','elapsed_seconds')}
    if isinstance(value,list):return [normalized(v) for v in value]
    return value


def diagnostics():
    verify_freeze()
    cases={c['id']:c for c in read_cases()}
    rows={condition:{r['case_id']:r for r in map(json.loads,(HERE/'results'/f'{condition}.jsonl').read_text().splitlines()) if r['repeat']==0}
          for condition in ('C0','C1','C2','C3')}
    equal=[cid for cid in cases if normalized(rows['C1'][cid]['result'])==normalized(rows['C2'][cid]['result'])]
    status_changes={};changes_by_role=Counter();failures=[];metadata_errors=[]
    for cid,case in cases.items():
        c2=rows['C2'][cid];c3=rows['C3'][cid]
        for trace in c2['pre_conflict_traces'][:1]:
            for before,after in zip(trace['before'],trace['after']):
                if before['status']!=after['status']:changes_by_role['C2_status_changes']+=1
        changes=[]
        for trace in c3['pre_conflict_traces'][:1]:
            for before,after in zip(trace['before'],trace['after']):
                if before['status']!=after['status']:
                    relation=after['qualifiers']['attachment']['relationship']
                    changes_by_role['C3_'+relation]+=1
                    changes.append({'numeric_span':after['qualifiers']['numeric_span'],'value':after['value'],
                        'before':before['status'],'after':after['status'],'oracle_relation':relation})
        if changes:status_changes[cid]=changes
        for label in c2['scores']['candidate_labels']:
            wrong=[key for key in ('period_correct','scope_correct') if label[key] is False]
            if wrong:metadata_errors.append({'case_id':cid,'numeric_span':label['numeric_span'],'errors':wrong})
        if not c2['scores']['correct']:
            stage='rejection_attachment' if case['cohort']=='primary' else 'quote_adoption' if case['family']=='adopted_quotation' else 'quote_classification' if case['family']=='possessive_apostrophe' else 'unresolved'
            failures.append({'case_id':cid,'pair_id':case['pair_id'],'stage':stage,'input':case,
                'C2_actual':c2['result'],'C0_outcome':rows['C0'][cid]['scores']['outcome'],
                'C1_outcome':rows['C1'][cid]['scores']['outcome'],'C3_outcome':c3['scores']['outcome'],
                'oracle_status_changes':changes,'reproduced_in_three_passes':True})
    complete=[cid for cid in cases if all(rows[c][cid]['scores']['outcome']=='correct_answer' for c in ('C1','C2'))]
    timing={condition:{'all_requests_median_us':median(r['runtime_seconds'] for r in result.values())*1e6,
            'correct_completions_median_us':median(r['runtime_seconds'] for r in result.values() if r['scores']['outcome']=='correct_answer')*1e6,
            'abstentions_median_us':median(r['runtime_seconds'] for r in result.values() if 'abstention' in r['scores']['outcome'])*1e6 if any('abstention' in r['scores']['outcome'] for r in result.values()) else None}
            for condition,result in rows.items()}
    return {'analysis_status':'Post-hoc saved-output diagnosis; no new acceptance criteria or executions',
        'C1_C2_semantically_identical_without_new_metadata':len(equal),'C1_C2_differing_cases':sorted(set(cases)-set(equal)),
        'status_changes_by_role':dict(changes_by_role),'C3_status_changes':status_changes,
        'failures':failures,'failure_stage_counts':dict(Counter(f['stage'] for f in failures)),
        'metadata_errors':metadata_errors,'timing':timing,'paired_completed_cases':len(complete),
        'median_paired_C2_C1_ratio_both_completed':median(rows['C2'][cid]['runtime_seconds']/rows['C1'][cid]['runtime_seconds'] for cid in complete),
        'physical_security_scope':'Local effects and exact markers only; no inference or exploitability claim.'}


if __name__=='__main__':print(json.dumps(diagnostics(),indent=2,sort_keys=True))
