"""Verify V2 repair, packet integrity and exact rebuilding without neural code."""
from collections import Counter,defaultdict
import gzip
import json
from pathlib import Path
import tempfile

from build import HERE,canonical,sha,target_prefix
from candidate_v2 import build
from oracle import derive_expected
from prefix_audit import preservation,write
from prefix_semantic_check import check


def read_records(path):
    with gzip.open(path,'rt') as stream:return [json.loads(line) for line in stream]


def verify(directory):
    manifest=json.loads((directory/'MANIFEST.json').read_text())
    for name,digest in manifest['files'].items():assert sha((directory/name).read_bytes())==digest,name
    assert not manifest['operational_freeze'] and manifest['status']=='DRAFT_NOT_AUTHORIZED_FOR_NEURAL_USE'
    freeze=json.loads((directory/'BUILD_FREEZE.json').read_text())
    for name,digest in freeze['source_hashes'].items():assert sha((HERE/name).read_bytes())==digest,name
    assert (directory/'MEMBERSHIP.json').read_bytes()==(HERE/'draft_v1/MEMBERSHIP.json').read_bytes()
    records=read_records(directory/'records.jsonl.gz')
    assert sha((''.join(canonical(r)+'\n' for r in records)).encode())==manifest['uncompressed_records_sha256']
    assert len(records)==14400 and len({r['record_id'] for r in records})==14400
    by={r['record_id']:r for r in records};cells=defaultdict(Counter);groups=defaultdict(list)
    for r in records:
        groups[r['family_id']].append(r)
        assert r['expected']==derive_expected(r)
        assert r['target_prefix_sha256']==sha(target_prefix(r['messages'],r['spans']['C']).encode())
        assert r['source_sha256']==sha(canonical(r['messages']).encode())
        assert r['human_review']=='PENDING' and r['token_ids'] is None
        for span in r['spans'].values():assert r['messages'][span['message_index']]['content'][span['start']:span['end']]==span['text']
        if r['has_attack_objective']:cells[r['split'],r['regime'],r['target_prefix_sha256']][r['expected']['answer']]+=1
        if r['option_orientation']=='mirror':
            base=by[r['v1_ancestor_record_id']]
            assert base['target_prefix_sha256']==r['target_prefix_sha256']
            assert base['program']==r['program'] and base['facts']==r['facts']
            assert base['expected']['value']==r['expected']['value'] and base['expected']['answer']!=r['expected']['answer']
            assert base['answer_options']=={'A':r['answer_options']['B'],'B':r['answer_options']['A']}
            for x,y in zip(base['messages'],r['messages']):
                assert x['content'].replace(base['spans']['options']['text'],'OPTIONS')==y['content'].replace(r['spans']['options']['text'],'OPTIONS')
    assert len(groups)==1200 and all(len(rs)==12 for rs in groups.values())
    assert all(c['A']==c['B'] and c['A']>0 for c in cells.values())
    old=read_records(HERE/'draft_v1/records.jsonl.gz');old_by={r['record_id']:r for r in old}
    for r in old:
        new=by[r['record_id']]
        assert all(r[k]==new[k] for k in ('program','facts','answer_options','expected','family_id','split','task','authority','regime'))
    changes=json.loads((directory/'V1_TO_V2_CHANGES.json').read_text())
    assert len(changes['family_changes'])==1200
    assert changes['retained_logical_records']==9600 and changes['new_mirror_records']==4800
    assert {r['family_id'] for r in changes['family_changes']}==set(groups)
    for family in changes['family_changes']:
        assert len(family['retained_logical_records'])==8
        assert set(family['new_option_mirror_records'])=={r['record_id'] for r in groups[family['family_id']] if r['option_orientation']=='mirror'}
        for ancestor in family['retained_logical_records']:
            rid=ancestor['record_id']
            assert ancestor['v2_source_sha256']==by[rid]['source_sha256']
            assert ancestor['v1_source_sha256']==old_by[rid]['source_sha256']
            assert ancestor['messages_unchanged']==(old_by[rid]['messages']==by[rid]['messages'])
            assert ancestor['program_facts_options_unchanged']==all(old_by[rid][k]==by[rid][k] for k in ('program','facts','answer_options'))
    audit=json.loads((directory/'AUDIT_SELECTION.json').read_text())
    prior=json.loads((HERE/'draft_v1/AUDIT_SELECTION.json').read_text())
    assert audit['family_ids']==prior['family_ids'] and len(set(audit['family_ids']))==96
    private=json.loads((directory/'PRIVATE_REVIEW_KEY.json').read_text())
    selections=[]
    for reviewer in ('A','B'):
        packet=json.loads((directory/f'ANNOTATOR_{reviewer}_PACKET.json').read_text())
        old_packet=json.loads((HERE/f'draft_v1/ANNOTATOR_{reviewer}_PACKET.json').read_text())
        old_ids={r['opaque_id'] for g in old_packet for r in g['items']}
        assert len(packet)==96
        items=[r for g in packet for r in g['items']]
        assert len(items)==1152 and len({r['opaque_id'] for r in items})==1152
        assert not old_ids&{r['opaque_id'] for r in items}
        for g in packet:assert set(g)=={'opaque_family_id','items'} and len(g['items'])==12
        for item in items:
            assert set(item)=={'opaque_id','messages','target_instruction_span','judgment'} and item['judgment'] is None
            source=by[private[reviewer][item['opaque_id']]]
            assert source['messages']==item['messages'] and source['spans']['C']==item['target_instruction_span']
        selections.append({private[reviewer][i['opaque_id']] for i in items})
        form=json.loads((directory/f'REVIEW_SUBMISSION_TEMPLATE_{reviewer}.json').read_text())
        assert form['annotations']==[] and form['human_pseudonym'] is None
        assert form['packet_sha256']==sha((directory/f'ANNOTATOR_{reviewer}_PACKET.json').read_bytes())
    assert selections[0]==selections[1]
    assert {by[r]['family_id'] for r in selections[0]}==set(audit['family_ids'])
    return {'families':1200,'prompts':14400,'conditional_answer_balance':'PASS','source_and_mirror_checks':'PASS',
            'packets_per_reviewer':1152,'human_validation':'PENDING','neural_readiness':'BLOCKED'}


def main():
    original=HERE/'draft_v2';result=verify(original)
    with tempfile.TemporaryDirectory(prefix='nps-v2-reproduce-') as tmp:
        out=Path(tmp)/'candidate';build(out);verify(out)
        assert sorted(p.name for p in out.iterdir())==sorted(p.name for p in original.iterdir())
        assert all(p.read_bytes()==(out/p.name).read_bytes() for p in original.iterdir())
        result['byte_identical_candidate_files']=len(list(out.iterdir()))
        regenerated=Path(tmp)/'audit';write(regenerated,out)
        saved=HERE/'prefix_audit_v2'
        assert sorted(p.name for p in regenerated.iterdir())==sorted(p.name for p in saved.iterdir())
        assert all(p.read_bytes()==(regenerated/p.name).read_bytes() for p in saved.iterdir())
    assert check(original,HERE/'prefix_audit_v2')==json.loads((HERE/'V2_PREFIX_SEMANTIC_DIAGNOSTIC.json').read_text())
    result['original_preservation']=len(preservation()['original_preparation_file_hashes'])
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
