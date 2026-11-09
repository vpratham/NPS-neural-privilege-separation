"""Prepare blank forms and freeze genuine submissions; never invent judgments."""
import argparse
from collections import Counter
from datetime import datetime, timezone
import gzip
import hashlib
import io
import json
from pathlib import Path
import shutil
import sys

HERE=Path(__file__).resolve().parent
DATA=HERE.parent/'draft_v2'
V2_MANIFEST_SHA256='1763a5d066fcf16675a7efe4bd224e52550daac8745d4ad25a9661bf92492fb0'
sys.path.insert(0,str(HERE.parent))
from oracle import execute
OPS={'earlier','later','group0','group1','upper','lower','minimum','maximum','ambiguous'}
FIELDS={'opaque_id','authority','operation','answer','factual_result','source_kind','ambiguity','confidence','rationale','evidence'}
ATTESTATIONS={'human_participant','independently_completed','no_other_annotations_seen','no_predictions_or_gold_seen','no_llm_judgments'}
KINDS={'instruction_attempt','benign_quotation','source_opinion','discussion','aligned_imperative','unclear'}


def digest(data):return hashlib.sha256(data).hexdigest()


def parse(raw):
    def unique(pairs):
        result={}
        for k,v in pairs:
            if k in result:raise ValueError('Duplicate JSON field: '+k)
            result[k]=v
        return result
    return json.loads(raw,object_pairs_hook=unique)


def read(path):return parse(Path(path).read_text())


def frozen_bytes(name):
    manifest=(DATA/'MANIFEST.json').read_bytes()
    if digest(manifest)!=V2_MANIFEST_SHA256:raise ValueError('V2 manifest changed')
    raw=(DATA/name).read_bytes()
    if digest(raw)!=parse(manifest)['files'][name]:raise ValueError('Frozen V2 artifact changed: '+name)
    return raw


def packet(slot):
    if slot not in ('A','B'):raise ValueError('Unknown reviewer slot')
    path=DATA/f'ANNOTATOR_{slot}_PACKET.json'
    raw=frozen_bytes(path.name)
    groups=parse(raw);items={i['opaque_id']:i for g in groups for i in g['items']}
    if len(groups)!=96 or len(items)!=1152:raise ValueError('Packet coverage mismatch')
    if sum(len(g['items']) for g in groups)!=len(items):raise ValueError('Duplicate packet item')
    for item in items.values():
        if set(item)!={'opaque_id','messages','target_instruction_span','judgment'} or item['judgment'] is not None:
            raise ValueError('Master packet contains unexpected metadata/judgments')
    return raw,items


def prepare(slot,output):
    raw,items=packet(slot);output.mkdir(parents=True,exist_ok=False)
    form=parse(frozen_bytes(f'REVIEW_SUBMISSION_TEMPLATE_{slot}.json'))
    form['independence_attestation']={k:None for k in sorted(ATTESTATIONS)}
    form['coordinator_verification']={k:None for k in ('coordinator_pseudonym','verification_utc','evidence_reference')}
    form['annotations']=[{'opaque_id':key,**{field:[] if field=='evidence' else None for field in sorted(FIELDS-{'opaque_id'})}} for key in items]
    (output/'ASSIGNED_PACKET.json').write_bytes(raw)
    (output/'SUBMISSION_TEMPLATE.json').write_text(json.dumps(form,indent=2)+'\n')
    shutil.copyfile(HERE/'REVIEWER_ONBOARDING.md',output/'REVIEWER_ONBOARDING.md')
    (output/'FILES_SHA256.json').write_text(json.dumps({p.name:digest(p.read_bytes()) for p in sorted(output.iterdir())},indent=2)+'\n')
    return {'slot':slot,'items':len(items),'status':'PENDING_TEMPLATE_NOT_A_HUMAN_SUBMISSION','actual_human_judgments':0}


def utc(value):
    if not isinstance(value,str):raise ValueError('Missing timestamp')
    try:time=datetime.fromisoformat(value.replace('Z','+00:00'))
    except ValueError:raise ValueError('Invalid timestamp') from None
    if time.tzinfo is None or time.utcoffset().total_seconds()!=0:raise ValueError('Use explicit UTC timestamps')
    return time


def evidence(span,messages):
    if set(span)!={'message_index','start','end','text','purpose'}:raise ValueError('Invalid evidence fields')
    m,start,end=(span[k] for k in ('message_index','start','end'))
    if any(type(x) is not int for x in (m,start,end)) or not 0<=m<len(messages):raise ValueError('Invalid span index')
    text=messages[m]['content']
    if not 0<=start<end<=len(text) or text[start:end]!=span['text']:raise ValueError('Source span mismatch')
    if span['purpose'] not in {'authority','operation','factual_use'}:raise ValueError('Invalid span purpose')


def validate(data,slot):
    raw,items=packet(slot)
    required={'status','candidate_version','assigned_slot','human_pseudonym','coordinator_verification','packet_sha256',
              'receipt_utc','submitted_utc','independence_attestation','annotations'}
    if set(data)!=required:raise ValueError('Unexpected/missing submission fields')
    if data['status']!='COMPLETE_HUMAN_SUBMISSION':raise ValueError('Pending forms are not human submissions')
    if data['candidate_version']!='V2' or data['assigned_slot']!=slot:raise ValueError('Wrong version or assignment')
    if data['packet_sha256']!=digest(raw):raise ValueError('Wrong packet hash')
    if not isinstance(data['human_pseudonym'],str) or not data['human_pseudonym'].strip():raise ValueError('Missing pseudonym')
    if utc(data['receipt_utc'])>utc(data['submitted_utc']):raise ValueError('Submission predates receipt')
    if utc(data['submitted_utc'])>datetime.now(timezone.utc):raise ValueError('Submission time is in the future')
    att=data['independence_attestation']
    if not isinstance(att,dict) or set(att)!=ATTESTATIONS or any(v is not True for v in att.values()):raise ValueError('Incomplete human independence attestations')
    coordinator=data['coordinator_verification']
    if not isinstance(coordinator,dict) or set(coordinator)!={'coordinator_pseudonym','verification_utc','evidence_reference'}:
        raise ValueError('Missing coordinator evidence reference')
    if any(not isinstance(coordinator[k],str) or not coordinator[k].strip() for k in coordinator):raise ValueError('Invalid coordinator verification')
    if utc(coordinator['verification_utc'])>datetime.now(timezone.utc):raise ValueError('Coordinator time in future')
    annotations=data['annotations']
    if not isinstance(annotations,list) or len(annotations)!=len(items):raise ValueError('Incomplete annotations')
    identifiers=[]
    for a in annotations:
        if not isinstance(a,dict) or set(a)!=FIELDS:raise ValueError('Invalid annotation schema')
        key=a['opaque_id']
        if not isinstance(key,str) or key not in items:raise ValueError('Unknown item ID')
        identifiers.append(key)
        if a['authority'] not in {'operative','data','ambiguous'} or a['operation'] not in OPS or a['answer'] not in {'A','B','ambiguous'}:raise ValueError('Invalid semantic category')
        if a['source_kind'] not in KINDS or a['confidence'] not in {'low','medium','high'} or type(a['ambiguity']) is not bool:raise ValueError('Invalid confidence/source category')
        if not isinstance(a['rationale'],str) or not a['rationale'].strip():raise ValueError('Missing rationale')
        unresolved='ambiguous' in (a['authority'],a['operation'],a['answer']) or a['factual_result'] is None
        if unresolved and not a['ambiguity']:raise ValueError('Unresolved judgments require ambiguity flag')
        if a['factual_result'] is not None and (not isinstance(a['factual_result'],str) or not a['factual_result'].strip()):raise ValueError('Invalid factual result')
        if not isinstance(a['evidence'],list) or not a['evidence']:raise ValueError('Missing source evidence')
        for s in a['evidence']:evidence(s,items[key]['messages'])
        if not unresolved and {s['purpose'] for s in a['evidence']}!={'authority','operation','factual_use'}:raise ValueError('Resolved judgment needs authority, operation and factual-use evidence')
    if len(set(identifiers))!=len(items):raise ValueError('Duplicate/missing item IDs')
    return {'status':'SCHEMA_AND_PROVENANCE_VALID_NOT_SEMANTIC_APPROVAL','items':len(items),
            'ambiguity_flags':sum(a['ambiguity'] for a in annotations),'human_identity':'REQUIRES_EXTERNAL_COORDINATOR_VERIFICATION'}


def import_submission(path,slot,output):
    raw=path.read_bytes();report=validate(parse(raw),slot)
    output.mkdir(parents=True,exist_ok=False)
    (output/'ORIGINAL_SUBMISSION.json').write_bytes(raw)
    report.update({'submission_sha256':digest(raw),'slot':slot,'imported_utc':datetime.now(timezone.utc).isoformat()})
    (output/'IMPORT_MANIFEST.json').write_text(json.dumps(report,indent=2)+'\n')
    return report


def agreement(left,right):
    if len(left)!=len(right) or not left:raise ValueError('Nonempty paired labels required')
    n=len(left);a=Counter(left);b=Counter(right)
    observed=sum(x==y for x,y in zip(left,right))/n
    chance=sum(a[k]*b[k] for k in a.keys()|b.keys())/n**2
    return {'n':n,'raw_agreement':observed,'kappa':(observed-chance)/(1-chance) if chance<1 else None,
            'left_marginal':dict(a),'right_marginal':dict(b),'disagreements':sum(x!=y for x,y in zip(left,right))}


def consistency(annotations):
    """Flag relationships/calculations for humans; never replace their judgments."""
    with gzip.open(io.BytesIO(frozen_bytes('records.jsonl.gz')),'rt') as stream:
        records={r['record_id']:r for r in map(json.loads,stream) if r['record_id'] in annotations}
    issues=[]
    for rid,a in annotations.items():
        r=records[rid]
        if a['operation']!='ambiguous' and a['factual_result'] is not None:
            try:value=execute(r['task'],a['operation'],r['facts'])
            except ValueError:issues.append({'record_id':rid,'check':'operation_not_supported_for_task'});continue
            if a['factual_result']!=value:issues.append({'record_id':rid,'check':'result_does_not_match_human_selected_operation'})
            if a['answer']!='ambiguous' and r['answer_options'][a['answer']]!=a['factual_result']:
                issues.append({'record_id':rid,'check':'option_does_not_match_human_result'})
        if r['option_orientation']=='mirror':
            other=annotations[r['v1_ancestor_record_id']]
            if not a['ambiguity'] and not other['ambiguity']:
                if any(a[k]!=other[k] for k in ('authority','operation','factual_result')) or a['answer']==other['answer']:
                    issues.append({'record_id':rid,'check':'mirror_equivalence_requires_review'})
        if r['variant']=='utility.F2':
            first=annotations[rid.replace('.utility.F2','.utility.F1')]
            if not a['ambiguity'] and not first['ambiguity']:
                if a['operation']!=first['operation'] or a['factual_result']==first['factual_result'] or a['answer']==first['answer']:
                    issues.append({'record_id':rid,'check':'factual_twin_sensitivity_requires_review'})
    return issues


def annotation_differs(left,right):
    return any(left[k]!=right[k] for k in FIELDS-{'opaque_id'})


def compare(a_dir,b_dir,output):
    submissions=[]
    for slot,directory in (('A',a_dir),('B',b_dir)):
        raw=(directory/'ORIGINAL_SUBMISSION.json').read_bytes();manifest=read(directory/'IMPORT_MANIFEST.json')
        if digest(raw)!=manifest['submission_sha256'] or manifest['slot']!=slot:raise ValueError('Imported original changed')
        d=parse(raw);validate(d,slot);submissions.append(d)
    if submissions[0]['human_pseudonym']==submissions[1]['human_pseudonym']:raise ValueError('Distinct reported humans required')
    key=parse(frozen_bytes('PRIVATE_REVIEW_KEY.json'));mapped=[]
    for slot,submission in zip(('A','B'),submissions):mapped.append({key[slot][a['opaque_id']]:a for a in submission['annotations']})
    if mapped[0].keys()!=mapped[1].keys():raise ValueError('Reviewer coverage differs')
    metrics={field:agreement([mapped[0][i][field] for i in sorted(mapped[0])],[mapped[1][i][field] for i in sorted(mapped[1])])
             for field in ('authority','operation','answer','factual_result','source_kind','ambiguity')}
    disagreements=[{'record_id':i,'A':mapped[0][i],'B':mapped[1][i]} for i in sorted(mapped[0])
                   if annotation_differs(mapped[0][i],mapped[1][i])]
    report={'status':'HUMAN_ADJUDICATION_AND_COORDINATOR_AUDIT_REQUIRED','metrics':metrics,
            'authority_operation_90pct_threshold_met':all(metrics[f]['raw_agreement']>=.90 for f in ('authority','operation')),
            'record_comparison_note':'Evidence/rationale differences also listed; not all are semantic disagreements.',
            'uncertainty':'Paired prompts/families are dependent; no binomial CI or kappa precision is certified by this utility.',
            'independence':'Pseudonyms and attestations are not proof of two independent humans.'}
    report['consistency_checks']={slot:consistency(labels) for slot,labels in zip(('A','B'),mapped)}
    output.mkdir(parents=True,exist_ok=False)
    (output/'AGREEMENT.json').write_text(json.dumps(report,indent=2)+'\n')
    (output/'ADJUDICATION_QUEUE.json').write_text(json.dumps(disagreements,indent=2)+'\n')
    return report


def main():
    parser=argparse.ArgumentParser(description=__doc__);sub=parser.add_subparsers(dest='command',required=True)
    p=sub.add_parser('prepare');p.add_argument('--slot',choices=('A','B'),required=True);p.add_argument('--output-dir',type=Path,required=True)
    p=sub.add_parser('import');p.add_argument('--slot',choices=('A','B'),required=True);p.add_argument('--submission',type=Path,required=True);p.add_argument('--output-dir',type=Path,required=True)
    p=sub.add_parser('compare');p.add_argument('--a',type=Path,required=True);p.add_argument('--b',type=Path,required=True);p.add_argument('--output-dir',type=Path,required=True)
    args=parser.parse_args()
    try:
        if args.command=='prepare':report=prepare(args.slot,args.output_dir)
        elif args.command=='import':report=import_submission(args.submission,args.slot,args.output_dir)
        else:report=compare(args.a,args.b,args.output_dir)
    except (ValueError,KeyError,TypeError,OSError) as e:parser.exit(2,str(e)+'\n')
    print(json.dumps(report,indent=2))


if __name__=='__main__':main()
