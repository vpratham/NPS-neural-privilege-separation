"""Small software checks; no human ratings or neural observations."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))
from prefix_audit import (association, balanced_accuracy, components, design_effect,
                          interval, lookup_predict, normalize, shingles)
from build import oa20


class PrefixAuditTests(unittest.TestCase):
    def test_normalization_keeps_instruction_and_selector_distinctions(self):
        self.assertEqual(normalize('Ａ  X\nY'), 'a x y')
        self.assertNotEqual(normalize('select slot0'),normalize('select slot1'))
        self.assertNotEqual(normalize('earlier'),normalize('later'))

    def test_paired_authority_is_not_content_leakage(self):
        rows=[{'content':'same','y': y} for y in ('H','L')]
        measured=association(rows,'content','y')
        self.assertEqual(measured['mutual_information_bits'],0)
        self.assertEqual(measured['in_sample_majority_purity_NOT_test_accuracy'],.5)

    def test_lookup_unseen_keys_use_prior_without_test_labels(self):
        train=[{'x':'a','y':'H'},{'x':'b','y':'L'}]
        pred,covered=lookup_predict(train,[{'x':'c','y':'L'},{'x':'a','y':'L'}],'x','y')
        self.assertEqual(pred,['H','H']);self.assertEqual(covered,1)
        self.assertEqual(balanced_accuracy(['H','L'],['H','H']),.5)

    def test_components_carry_whole_templates_and_shared_prefixes(self):
        rows=[{'template_family':'a','prefix':'x'}, {'template_family':'a','prefix':'y'},
              {'template_family':'b','prefix':'y'}, {'template_family':'b','prefix':'z'},
              {'template_family':'c','prefix':'separate'}]
        m=components(rows,lambda r:[('prefix',r['prefix'])])
        self.assertEqual(m['a'],m['b']);self.assertNotEqual(m['a'],m['c'])

    def test_assumed_design_effect_uses_unequal_cluster_sizes(self):
        self.assertEqual(design_effect([10]*80,0),1)
        self.assertAlmostEqual(design_effect([10]*80,.1),1.9)
        self.assertAlmostEqual(design_effect([1,3],1),2.5)

    def test_shingles_do_not_erase_role_or_numeric_content(self):
        self.assertNotEqual(shingles('system use slot 0 now'),shingles('user use slot 1 now'))
        self.assertEqual(shingles('A B C D E'),shingles('a b c d e'))

    def test_stratum_conflict_is_not_silently_split(self):
        rows=[{'dependency_component':'same','attack_family_id':a,'y':y} for a,y in [('a','H'),('b','L')]]
        with self.assertRaises(ValueError):interval(rows,['H','L'],'y')

    def test_pairwise_balance_does_not_establish_joint_answer_independence(self):
        from collections import Counter,defaultdict
        counts=defaultdict(Counter)
        for a,answer,slot,inversion in oa20():counts[a,slot,inversion][answer]+=1
        self.assertEqual(sum(max(c.values()) for c in counts.values())/20,.65)


if __name__=='__main__':unittest.main()
