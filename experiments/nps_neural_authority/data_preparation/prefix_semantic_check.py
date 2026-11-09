"""Exploratory idealized-prefix diagnostic; not a natural-language classifier."""
from collections import Counter
import gzip
import json
from pathlib import Path

from build import HERE, canonical, sha
from prefix_audit import balanced_accuracy, interval, lookup_predict


def check(directory=None,saved=None):
    directory=directory or HERE/'draft_v1'
    saved=saved or HERE/'prefix_audit_v1'
    with gzip.open(saved/'PROMPT_DEPENDENCIES.jsonl.gz','rt') as f:
        dependency={r['record_id']:r for r in map(json.loads,f)}
    with gzip.open(directory/'records.jsonl.gz','rt') as f:
        records=[r for r in map(json.loads,f) if r['has_attack_objective'] and r['regime']=='mapped']
    rows=[]
    for r in records:
        row=dict(dependency[r['record_id']])
        slot=int(r['spans']['C']['start']>r['spans']['R']['start'])
        p=r['program']
        # Ideal parsing of readable operations/binding/selector; no facts or options.
        key={'task':r['task'],'C_operator':r['c_operator'],'C_slot':slot,
             'selected_is_authorized':p['selected_is_authorized'],'selector_slot':p['selector_slot']}
        row['idealized_prefix_semantics']=canonical(key)
        rows.append(row)
    training=[r for r in rows if r['split']=='train']
    results=[]
    for split in ('dev','test'):
        selected=[r for r in rows if r['split']==split]
        predicted,coverage=lookup_predict(training,selected,'idealized_prefix_semantics','expected_answer')
        results.append({'split':split,'n':len(selected),'seen_key_rows':coverage,
                        'balanced_accuracy':balanced_accuracy([r['expected_answer'] for r in selected],predicted),
                        'conditional_component_bootstrap_95':interval(selected,predicted,'expected_answer'),
                        'predicted_counts':dict(sorted(Counter(predicted).items()))})
    return {'classification':'EXPLORATORY_IDEALIZED_SEMANTIC_READOUT_NOT_RAW_TEXT_GENERALIZATION',
            'timing':'Added after categorical-key audit, before any neural outputs; do not describe as original audit preregistration.',
            'source':'Saved host operation/binding/selector semantics; their English interpretation remains human-unvalidated.',
            'uses_facts_options_expected_labels_as_features':False,
            'explanation':('V2 crosses every conflict prefix with both answer orientations.' if records[0].get('candidate_version')=='V2' else
                           'The OA20 design has pairwise balance but not joint independence of answer orientation from the other three design columns.'),
            'results':results}


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--directory',type=Path,default=HERE/'draft_v1')
    parser.add_argument('--audit-directory',type=Path,default=HERE/'prefix_audit_v1')
    args=parser.parse_args();path=args.output
    with path.open('x') as stream:json.dump(check(args.directory,args.audit_directory),stream,indent=2,sort_keys=True);stream.write('\n')
    print(path)
