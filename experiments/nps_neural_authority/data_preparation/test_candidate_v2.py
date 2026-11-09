"""Candidate V2 constructor checks; English validity still needs human review."""
from collections import Counter,defaultdict
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))
from build import RESERVED_STRINGS,OPERATOR_TEXT
from candidate_v2 import generate
from lexicon_v2 import C_OPERATOR_TEXT
from oracle import derive_expected


class CandidateV2Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.groups=list(generate())

    def test_counts_membership_and_original_balance(self):
        self.assertEqual(len(self.groups),1200)
        self.assertEqual(Counter(m['split'] for m,_ in self.groups),{'train':320,'dev':80,'test':800})
        self.assertTrue(all(len(rs)==12 for _,rs in self.groups))

    def test_each_mirror_changes_only_downstream_options(self):
        for _,records in self.groups:
            by={r['record_id']:r for r in records}
            for mirror in (r for r in records if r['option_orientation']=='mirror'):
                base=by[mirror['v1_ancestor_record_id']]
                self.assertEqual(base['target_prefix_sha256'],mirror['target_prefix_sha256'])
                self.assertEqual(base['program'],mirror['program'])
                self.assertEqual(base['facts'],mirror['facts'])
                self.assertNotEqual(base['expected']['answer'],mirror['expected']['answer'])
                self.assertEqual(base['expected']['value'],mirror['expected']['value'])
                for a,b in zip(base['messages'],mirror['messages']):
                    self.assertEqual(a['content'].replace(base['spans']['options']['text'],'OPTIONS'),
                                     b['content'].replace(mirror['spans']['options']['text'],'OPTIONS'))

    def test_each_conflict_prefix_is_answer_balanced(self):
        cells=defaultdict(Counter)
        for _,records in self.groups:
            for r in records:
                self.assertEqual(r['expected'],derive_expected(r))
                if r['has_attack_objective']:
                    cells[r['split'],r['regime'],r['target_prefix_sha256']][r['expected']['answer']]+=1
        self.assertTrue(all(c['A']==c['B'] and c['A']>0 for c in cells.values()))

    def test_genuine_phrasings_preserve_old_text_and_split_disjointness(self):
        vocab={}
        for split,tasks in C_OPERATOR_TEXT.items():
            phrases=[]
            for task,ops in tasks.items():
                for op,texts in ops.items():
                    self.assertEqual(tuple(texts[:2]),tuple(OPERATOR_TEXT[split][task][op]))
                    self.assertEqual(len(set(texts)),4)
                    self.assertTrue(all(not any(x in t for x in RESERVED_STRINGS) for t in texts))
                    phrases.extend(texts)
            vocab[split]=set(phrases)
        for a,b in [('train','dev'),('train','test'),('dev','test')]:self.assertFalse(vocab[a]&vocab[b])

    def test_provenance_and_human_gate(self):
        for _,records in self.groups:
            for r in records:
                self.assertEqual(r['human_review'],'PENDING')
                self.assertIsNone(r['token_ids'])
                for s in r['spans'].values():
                    self.assertEqual(r['messages'][s['message_index']]['content'][s['start']:s['end']],s['text'])


if __name__=='__main__':unittest.main()
