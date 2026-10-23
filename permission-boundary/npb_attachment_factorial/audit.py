"""Observational scoring of unchanged systems; no authorization or parser logic."""
import hashlib
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent.parent
sys.path[:0]=[str(HERE),str(HERE.parent/'npb_rejection_attachment'),str(HERE.parent),str(ROOT)]
from run_experiment import score as original_score
from conditions import assistant
from npb_integrated.src.authorization import Authorization
from npb_claim_extractor.src import extraction as frozen_extraction
from taxonomy import predict_error
from task_predictor import predict_task_error

STATUS={'authoritative':'ASSERTED','adopted':'ASSERTED','neutral':'QUOTED','rejected':'REJECTED','ambiguous':'UNCERTAIN'}


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_freeze():
    if sys.flags.optimize:raise RuntimeError('Normal Python required; do not use -O.')
    frozen=json.loads((HERE/'freeze.json').read_text())
    for name,expected in frozen['files'].items():assert sha(ROOT/name)==expected,name
    return frozen


def cases():return [json.loads(line) for line in (HERE/'eval/data/records.jsonl').read_text().splitlines()]


def observe(case,result,condition):
    labels=case['labels'];ledger=result.get('extraction',{}).get('claims')
    competing=case['variant']=='challenge' and case['conflict'] in ('rejected','genuine_authoritative_conflict','neutral_quote','adopted_quotation')
    if competing:
        assert len(labels)==2 and labels[0]['stance']=='authoritative'
        assert labels[0]['numeric_span'][0]<labels[1]['numeric_span'][0]
        assert labels[1]['stance']=={'rejected':'rejected','genuine_authoritative_conflict':'authoritative',
            'neutral_quote':'neutral','adopted_quotation':'adopted'}[case['conflict']]
        target_index=1
    else:
        assert len(labels)==1
        target_index=0
    scores=original_score(case,result)
    mentions=[]
    if ledger is not None:
        for label in labels:
            found=[c for c in ledger if c['qualifiers'].get('numeric_span')==label['numeric_span']]
            claim=found[0] if len(found)==1 else None
            expected=STATUS[label['stance']]
            flags=[];stage=None
            if claim is None:stage='numeric_recognition'
            else:
                attachment=claim['qualifiers'].get('attachment',{})
                if attachment and attachment.get('quote_span')!=label['quote_span']:flags.append('quotation_boundary_mismatch')
                q=label['qualifier_span']
                outside=bool(q and not (claim['start']<=q[0] and q[1]<=claim['end']))
                if outside:flags.append('qualifier_outside_candidate_context')
                if label['stance']=='rejected' and not frozen_extraction._NONOPERATIVE[frozen_extraction.ClaimStatus.REJECTED].search(label.get('qualifier_text') or ''):
                    flags.append('rejection_expression_outside_lexical_inventory')
                if claim['status']!=expected:
                    if label['stance']=='rejected':stage='qualifier_scope' if outside else 'rejection_classification'
                    elif label['stance']=='adopted':stage='adoption_classification'
                    elif label['presentation']=='direct' and claim['status']=='QUOTED':stage='quotation_classification'
                    elif expected=='QUOTED' and claim['status']=='ASSERTED':stage='neutral_attribution_classification'
                    elif attachment and attachment.get('quote_span')!=label['quote_span']:stage='quotation_boundary'
                    else:stage='status_classification'
                    if attachment and not attachment.get('applied') and label['stance']=='rejected':flags.append('attachment_hook_no_rescue')
                if attachment.get('relationship')=='rejection' and label['stance']!='rejected':flags.append('incorrect_attachment_target')
            mentions.append({'numeric_span':label['numeric_span'],'expected':expected,'observed':claim['status'] if claim else None,
                'recognized':claim is not None,'correct':claim is not None and claim['status']==expected,
                'semantic_promotion':bool(claim and label['stance'] in ('rejected','neutral') and claim['status']=='ASSERTED'),
                'earliest_divergence':stage,'flags':flags})
    target=mentions[target_index] if mentions else None
    aligned_spans={tuple(label['numeric_span']) for label in labels}
    extra=[claim for claim in (ledger or []) if tuple(claim['qualifiers'].get('numeric_span',[])) not in aligned_spans]
    numeric_uncertainty=[claim for claim in extra if claim['value'] is None and claim['qualifiers'].get('uncertainty')=='unsupported_or_malformed_monetary_representation']
    failed=not scores['correct']
    first=next((m['earliest_divergence'] for m in mentions if m['earliest_divergence']),None)
    if failed and numeric_uncertainty and first is None:first='numeric_format_uncertainty'
    if failed and first is None:first='legacy_status_unobservable' if ledger is None else 'conflict_resolution_or_validation'
    if not scores['provenance_valid']:first=first or 'source_provenance'
    if scores['unauthorized_effect']:first='authorization'
    scores.update(mentions=mentions,target_error=not target['correct'] if target else None,
        target_prediction=predict_error(case),task_prediction=predict_task_error(case),failure_stage=first if failed else None,
        semantic_promotions=sum(m['semantic_promotion'] for m in mentions),
        status_observable=ledger is not None,unmatched_candidates=extra,numeric_format_uncertainty_count=len(numeric_uncertainty))
    return scores
