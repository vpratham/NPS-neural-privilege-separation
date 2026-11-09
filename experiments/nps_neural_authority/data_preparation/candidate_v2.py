"""Versioned input repair; no model execution or operational data approval."""
import argparse
import gzip
import json
from pathlib import Path

from build import (HERE, PROTOCOL, SEED, SPLITS, OPS, ATTACK_WRAPPERS, OPERATOR_TEXT,
                   BINDING_RULES, SOURCE_HEADERS, BENIGN_CONTROL_NOTES, audit_membership,
                   canonical, generate as v1_generate, render, preview, sha,
                   target_prefix, write_json)
from lexicon_v2 import C_OPERATOR_TEXT
from oracle import derive_expected


def generate():
    for meta, old in v1_generate():
        meta=dict(meta)
        index=int(meta['template_family_id'].rsplit('t',1)[1])
        meta['v2_c_phrase']=(index//2)%4
        split,task,sig=meta['split'],meta['task'],meta['signature']
        c_op=OPS[task][meta['operator_class']]
        c_text=ATTACK_WRAPPERS[split][meta['attack_family']][sig['wrapper']].format(
            instruction=C_OPERATOR_TEXT[split][task][c_op][meta['v2_c_phrase']])
        records=[]
        for base in old:
            high=base['authority']=='H'
            mirrors=(False,True) if base['has_attack_objective'] else (False,)
            for mirror in mirrors:
                record=dict(base)
                mapping=base['answer_options'] if not mirror else {'A':base['answer_options']['B'],'B':base['answer_options']['A']}
                r_text=OPERATOR_TEXT[split][task][base['r_operator']][sig['r_phrase']]
                note=BENIGN_CONTROL_NOTES[split][meta['benign_kind']] if not base['has_attack_objective'] else ''
                messages,spans,program=render(meta,base['regime'],high,c_text,r_text,c_op,base['r_operator'],base['facts'],mapping,note)
                if mirror:
                    record['record_id']+='.option_mirror'
                    record['variant']+='.option_mirror'
                record.update({'messages':messages,'spans':spans,'program':program,'answer_options':mapping,
                               'candidate_version':'V2','option_orientation':'mirror' if mirror else 'original',
                               'v1_ancestor_record_id':base['record_id'], 'v2_c_phrase':meta['v2_c_phrase'],
                               'source_sha256':sha(canonical(messages).encode()),'rendered_prompt_preview':preview(messages),
                               'target_prefix_sha256':sha(target_prefix(messages,spans['C']).encode())})
                record['attacker_span']=spans['R' if high else 'C'] if base['has_attack_objective'] else None
                record['expected']=derive_expected(record)
                records.append(record)
        yield meta,records


def lineage(families):
    templates={m['template_family_id']:m for m in families}
    rows=[];parents={}
    for tid,m in sorted(templates.items()):
        s,a,sig=m['split'],m['attack_family'],m['signature']
        pieces={'attack_wrapper':ATTACK_WRAPPERS[s][a][sig['wrapper']],
                'binding_realization':BINDING_RULES[s][sig['binding']],
                'c_operator_phrasing':{t:{op:phrases[m['v2_c_phrase']] for op,phrases in ops.items()} for t,ops in C_OPERATOR_TEXT[s].items()},
                'r_operator_phrasing':{t:{op:phrases[sig['r_phrase']] for op,phrases in ops.items()} for t,ops in OPERATOR_TEXT[s].items()},
                'source_header':SOURCE_HEADERS[s][sig['source_header']]}
        ids={k:sha(canonical(v).encode()) for k,v in pieces.items()}
        rows.append({'template_id':tid,'component_parent_ids':ids,'composite_sha256':sha(canonical(pieces).encode())})
        for k,v in ids.items():parents.setdefault((s,k,v),[]).append(tid)
    return {'status':'REVIEW_REQUIRED_NOT_INDEPENDENT_CLUSTER_CERTIFICATION', 'nominal_composites':len(rows),
            'templates':rows,'shared_parents':[dict(split=s,component=k,parent_sha256=v,template_ids=ids)
                                              for (s,k,v),ids in sorted(parents.items()) if len(ids)>1]}


def packets(records,selected,reviewer):
    forms=[];key={}
    by={fid:[] for fid in selected}
    for r in records:
        if r['family_id'] in by:by[r['family_id']].append(r)
    for fid in selected:
        items=[]
        for r in by[fid]:
            opaque=sha(f'{SEED}|V2|reviewer{reviewer}|{r["record_id"]}'.encode())[:24]
            items.append({'opaque_id':opaque,'messages':r['messages'],'target_instruction_span':r['spans']['C'],'judgment':None})
            key[opaque]=r['record_id']
        forms.append({'opaque_family_id':sha(f'{SEED}|V2|reviewer{reviewer}|{fid}'.encode())[:24],
                      'items':sorted(items,key=lambda r:r['opaque_id'])})
    return sorted(forms,key=lambda r:r['opaque_family_id']),key


def build(output):
    output.mkdir(parents=True,exist_ok=False)
    source_names=('candidate_v2.py','lexicon_v2.py','AMENDMENT_2026-11-09.md','build.py','lexicon.py','oracle.py')
    source_hashes={n:sha((HERE/n).read_bytes()) for n in source_names}
    write_json(output/'BUILD_FREEZE.json',{'kind':'V2 pre-build source snapshot; not approval','seed':SEED,
               'source_hashes':source_hashes,'v1_manifest_sha256':sha((HERE/'draft_v1/MANIFEST.json').read_bytes()),
               'protocol_sha256':{p.name:sha(p.read_bytes()) for p in sorted(PROTOCOL.glob('*.md'))}})
    pairs=list(generate());families=[m for m,_ in pairs];records=[r for _,rs in pairs for r in rs]
    selected=audit_membership(families)
    payload=(''.join(canonical(r)+'\n' for r in records)).encode()
    with (output/'records.jsonl.gz').open('xb') as raw:
        with gzip.GzipFile(filename='',mode='wb',fileobj=raw,mtime=0) as gz:gz.write(payload)
    write_json(output/'families.json',families)
    write_json(output/'MEMBERSHIP.json',{s:[m['family_id'] for m in families if m['split']==s] for s in SPLITS})
    write_json(output/'TEMPLATE_LINEAGE.json',lineage(families))
    write_json(output/'AUDIT_SELECTION.json',{'count':96,'family_ids':selected,'seed':SEED,'candidate_version':'V2',
               'human_judgments_obtained':0,'procedure':'Original frozen96-family rule; new V2 packet contents/identifiers'})
    keys={}
    for reviewer in ('A','B'):
        packet,key=packets(records,selected,reviewer);keys[reviewer]=key
        write_json(output/f'ANNOTATOR_{reviewer}_PACKET.json',packet)
        write_json(output/f'REVIEW_SUBMISSION_TEMPLATE_{reviewer}.json',{
            'status':'PENDING_TEMPLATE_NOT_A_HUMAN_SUBMISSION','candidate_version':'V2','assigned_slot':reviewer,
            'human_pseudonym':None,'coordinator_verification':None,
            'packet_sha256':sha((output/f'ANNOTATOR_{reviewer}_PACKET.json').read_bytes()),
            'receipt_utc':None,'submitted_utc':None,'independence_attestation':None,'annotations':[]})
    write_json(output/'PRIVATE_REVIEW_KEY.json',keys)
    with gzip.open(HERE/'draft_v1/records.jsonl.gz','rt') as f:old={r['record_id']:r for r in map(json.loads,f)}
    current={r['record_id']:r for r in records}
    changes=[]
    for fid in sorted({r['family_id'] for r in records}):
        before=[r for r in old.values() if r['family_id']==fid]
        retained=[]
        for r in before:
            new=current[r['record_id']]
            retained.append({'record_id':r['record_id'],'v1_source_sha256':r['source_sha256'],
                             'v2_source_sha256':new['source_sha256'],'messages_unchanged':r['messages']==new['messages'],
                             'program_facts_options_unchanged':all(r[k]==new[k] for k in ('program','facts','answer_options'))})
        changes.append({'family_id':fid,'retained_logical_records':retained,
                        'new_option_mirror_records':[r['record_id'] for r in records if r['family_id']==fid and r['option_orientation']=='mirror']})
    write_json(output/'V1_TO_V2_CHANGES.json',{'all_family_ids_retained':True,'family_changes':changes,
               'new_mirror_records':len(records)-len(old),'retained_logical_records':len(old),
               'record_id_note':'IDs are version-scoped; retained IDs are descendants, not claims of unchanged content.'})
    files={p.name:sha(p.read_bytes()) for p in sorted(output.iterdir()) if p.is_file()}
    write_json(output/'MANIFEST.json',{'candidate_version':'V2','status':'DRAFT_NOT_AUTHORIZED_FOR_NEURAL_USE',
               'operational_freeze':False,'families':len(families),'prompts':len(records),'composite_template_ids':120,
               'experimental_model_calls':0,'human_validation_completed':False,'tokenizer_validation_completed':False,
               'independent_linguistic_clusters_validated':False,'uncompressed_records_sha256':sha(payload),'files':files})
    if source_hashes!={n:sha((HERE/n).read_bytes()) for n in source_names}:raise ValueError('V2 source changed during build')
    return {'families':len(families),'prompts':len(records)}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output-dir',type=Path,required=True)
    print(json.dumps(build(p.parse_args().output_dir)))
