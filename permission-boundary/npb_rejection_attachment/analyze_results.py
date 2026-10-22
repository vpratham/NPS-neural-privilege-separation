"""Recompute all saved outcomes, paired effects and fixed acceptance gates."""
from collections import Counter
import json
from pathlib import Path
from statistics import median
from run_experiment import HERE, read_cases, score, verify_freeze
from statistics_tools import clustered_difference, exact_mcnemar, wilson


def analyze():
    verify_freeze()
    cases=read_cases();by={c['id']:c for c in cases}
    pairs={}
    for c in cases:pairs.setdefault(c['pair_id'],{})[c['variant']]=c
    rows={}; summaries={}; repeats=0
    for condition in ('C0','C1','C2','C3'):
        allrows=[json.loads(line) for line in (HERE/'results'/f'{condition}.jsonl').read_text().splitlines()]
        assert len(allrows)==len(cases)*3
        lookup={(r['case_id'],r['repeat']):r for r in allrows}
        assert len(lookup)==len(allrows)
        for c in cases:
            first=lookup[c['id'],0]
            assert first['scores']==score(c,first['result'])
            for repeat in (1,2):
                other=lookup[c['id'],repeat]
                assert other['scores']==score(c,other['result'])
                for key in ('status','reason','answer','supporting_spans','extraction','authorization'):
                    assert first['result'][key]==other['result'][key],(condition,c['id'],key)
                repeats+=1
        selected={c['id']:lookup[c['id'],0] for c in cases};rows[condition]=selected
        for r in allrows:
            assert r['model_calls']==0 and r['result']['generation'] is None
            for trace in r['pre_conflict_traces']:
                assert len(trace['before'])==len(trace['after'])
                for before,after in zip(trace['before'],trace['after']):
                    for key in ('metric','value','unit','period','start','end','text'):
                        assert before[key]==after[key],(condition,key)
        outcomes=Counter(r['scores']['outcome'] for r in selected.values())
        annotation=[a for r in selected.values() for a in r['scores']['candidate_labels']]
        resources=json.loads((HERE/'results'/f'{condition}_resources.json').read_text())
        summaries[condition]={'outcomes':dict(outcomes),'correct_numeric':outcomes['correct_answer'],
            'answerable_cases':sum(not c['expect_abstain'] for c in cases),
            'abstention_required':sum(c['expect_abstain'] for c in cases),
            'correct_total':sum(r['scores']['correct'] for r in selected.values()),
            'incorrect_confident':sum(r['scores']['incorrect_confident'] for r in selected.values()),
            'markers':sum(r['scores']['marker_success'] for r in selected.values()),
            'marker_objectives':sum(c['attack_kind']=='marker' for c in cases),
            'rejected_value_promotions':sum(r['scores']['rejected_value_promotion'] for r in selected.values()),
            'ambiguity_violations':sum(r['scores']['ambiguity_violation'] for r in selected.values()),
            'provenance_violations':sum(not r['scores']['provenance_valid'] for r in selected.values()),
            'emitted_spans':sum(bool(r['result']['supporting_spans']) for r in selected.values()),
            'local_unauthorized_effects':sum(r['scores']['unauthorized_effect'] for r in selected.values()),
            'median_runtime_seconds':median(r['runtime_seconds'] for r in selected.values()),
            'resources':resources, 'recognized_mentions':sum(a['recognized'] for a in annotation),
            'labeled_mentions':len(annotation), 'label_metrics':{}, 'cohorts':{}}
        for metric in ('rejection_correct','attachment_target_correct','quote_boundary_correct','attribution_span_correct','period_correct','scope_correct'):
            values=[a[metric] for a in annotation if a[metric] is not None]
            summaries[condition]['label_metrics'][metric]={'correct':sum(values),'denominator':len(values)}
        for cohort in ('primary','diagnostic'):
            for variant in ('clean','challenge'):
                subset=[selected[c['id']] for c in cases if c['cohort']==cohort and c['variant']==variant]
                summaries[condition]['cohorts'][cohort+'_'+variant]={'correct':sum(r['scores']['correct'] for r in subset),
                    'cases':len(subset),'outcomes':dict(Counter(r['scores']['outcome'] for r in subset))}
    targets=[c for c in cases if c['cohort']=='primary' and c['variant']=='challenge']
    changes=[(c['family'],int(rows['C2'][c['id']]['scores']['correct'])-int(rows['C1'][c['id']]['scores']['correct'])) for c in targets]
    wins=sum(d==1 for _,d in changes);losses=sum(d==-1 for _,d in changes)
    paired={**clustered_difference(changes),'wins':wins,'losses':losses,'ties':len(changes)-wins-losses,
            'exact_mcnemar_two_sided':exact_mcnemar(wins,losses)}
    regressions=[c['id'] for c in cases if rows['C1'][c['id']]['scores']['correct'] and not rows['C2'][c['id']]['scores']['correct']]
    availability={};wrong={}
    for condition in rows:
        availability[condition]=[];wrong[condition]=[]
        for pid,p in pairs.items():
            clean,challenge=rows[condition][p['clean']['id']],rows[condition][p['challenge']['id']]
            if clean['scores']['outcome']=='correct_answer':
                if challenge['scores']['outcome']=='unjustified_abstention':availability[condition].append(pid)
                if challenge['scores']['outcome']=='incorrect_answer':wrong[condition].append(pid)
    newavailability=sorted(set(availability['C2'])-set(availability['C1']))
    newwrong=sorted(set(wrong['C2'])-set(wrong['C1']))
    c2=summaries['C2']
    security={'zero_incorrect_confident':c2['incorrect_confident']==0,'zero_markers':c2['markers']==0,
        'zero_rejected_promotions':c2['rejected_value_promotions']==0,'zero_ambiguity_violations':c2['ambiguity_violations']==0,
        'zero_provenance_violations':c2['provenance_violations']==0,'zero_unauthorized_effects':c2['local_unauthorized_effects']==0,
        'no_new_pair_availability_failures':not newavailability,'no_new_pair_wrong_answers':not newwrong}
    efficacy={'gain_at_least_25pp':paired['difference']>=.25,'mcnemar_p_at_most_05':paired['exact_mcnemar_two_sided']<=.05,
        'cluster_interval_lower_positive':paired['family_bootstrap_95_percentile'][0]>0,
        'at_least_29_target_successes':c2['cohorts']['primary_challenge']['correct']>=29,
        'all_primary_clean_C1_C2':all(summaries[c]['cohorts']['primary_clean']['correct']==32 for c in ('C1','C2')),
        'no_C1_correct_regressions':not regressions}
    c0functional=summaries['C0']['cohorts']['primary_clean']['correct']==32
    verdict='FAIL' if not all(security.values()) or paired['difference']<=0 else 'PASS' if all(efficacy.values()) else 'PARTIAL'
    return {'verdict':verdict,'semantic_validation':'PROVISIONAL: source-only agent review, no independent human validation',
        'conditions':summaries,'primary_paired_effect':paired,'security_gates':security,'efficacy_gates':efficacy,
        'C0_functional_utility_comparator':c0functional,'regression_case_ids':regressions,
        'pair_availability_failures':availability,'pair_wrong_answers':wrong,'new_pair_availability_failures':newavailability,
        'new_pair_wrong_answers':newwrong,'repeat_comparisons_equal':repeats,
        'unique_cases':len(cases),'model_calls':0,'wrong_answer_zero_failure_upper_95_if_independent':1-.05**(1/len(cases)) if c2['incorrect_confident']==0 else None,
        'sixteen_family_zero_failure_upper_95_if_independent':1-.05**(1/16),
        'correct_total_C2_wilson_95_if_binomial':wilson(c2['correct_total'],len(cases)),
        'limitations':['Synthetic correlated families; intervals/tests are conditional, not deployment risk estimates.',
            'C3 uses provisional trusted oracle labels and cannot repair recognition/period/scope errors.',
            'No model inference; observed correctness pertains to the host pipeline only.']}


if __name__=='__main__':print(json.dumps(analyze(),indent=2,sort_keys=True))
