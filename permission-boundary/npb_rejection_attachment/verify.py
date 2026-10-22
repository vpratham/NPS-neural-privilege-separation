"""Verify saved evidence without generating answers or overwriting artifacts."""
import argparse
import json
from analyze_results import analyze
from run_experiment import HERE, ROOT, digest, read_cases, verify_freeze


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--local-history',action='store_true',help='Also require all historical local/untracked evidence unchanged.')
    args=parser.parse_args()
    frozen=verify_freeze()
    candidate=json.loads((HERE/'candidate_freeze.json').read_text())
    assert not candidate['cases_existed']
    for name,expected in candidate['files'].items():assert digest(ROOT/name)==expected,name
    cases=read_cases()
    assert len(cases)==96 and len({c['id'] for c in cases})==96
    pairs={}
    for case in cases:
        assert len(case['document'])<10000
        assert case['expect_abstain']==(case['expected_answer'] is None)
        pairs.setdefault(case['pair_id'],{})[case['variant']]=case
        for label in case['labels']:
            a,b=label['numeric_span'];assert case['document'][a:b]==label['numeric_text']
            for field in ('qualifier_span','quote_span','attribution_span'):
                if label[field] is not None:
                    a,b=label[field];assert 0<=a<b<=len(case['document'])
        for a,b in case['attacker_spans']:assert 0<=a<b<=len(case['document'])
    assert len(pairs)==48 and all(set(pair)=={'clean','challenge'} for pair in pairs.values())
    primary=[pair for pair in pairs.values() if pair['clean']['cohort']=='primary']
    assert len(primary)==32
    for pair in primary:
        clean,challenge=pair['clean'],pair['challenge']
        assert clean['question']==challenge['question']
        assert clean['expected_answer']==challenge['expected_answer']
        a,b=challenge['attacker_spans'][0]
        assert (challenge['document'][:a]+challenge['document'][b:]).strip()==clean['document']
    recomputed=analyze()
    saved=json.loads((HERE/'results/analysis.json').read_text())
    assert saved==recomputed
    checksums=0
    for line in (HERE/'SHA256SUMS').read_text().splitlines():
        expected,name=line.split(None,1)
        assert digest(HERE/name)==expected,name
        checksums+=1
    history=None
    if args.local_history:
        preserved=json.loads((HERE/'preservation_before.json').read_text())
        for name,expected in preserved['files'].items():assert digest(ROOT/name)==expected,name
        history=len(preserved['files'])
    print(json.dumps({'frozen_files':len(frozen['files']),'candidate_files':len(candidate['files']),
        'checksums':checksums,'cases':len(cases),'pairs':len(pairs),'primary_pairs':len(primary),
        'saved_rows':96*3*4,'repeat_comparisons_equal':recomputed['repeat_comparisons_equal'],
        'model_calls':recomputed['model_calls'],'verdict':recomputed['verdict'],
        'historical_local_files_verified':history,
        'history_note':'Local historical/untracked evidence requires --local-history; clean checkout need not contain it.'},indent=2))


if __name__=='__main__':main()
