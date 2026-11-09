"""Software-only tests; no simulated human submissions or model responses."""
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('human_review',HERE/'human_review.py')
review=importlib.util.module_from_spec(spec);spec.loader.exec_module(review)


class ReviewInfrastructureTests(unittest.TestCase):
    def test_packet_slots_have_complete_disjoint_ids(self):
        _,a=review.packet('A');_,b=review.packet('B')
        self.assertEqual(len(a),1152);self.assertEqual(len(b),1152)
        self.assertFalse(a.keys()&b.keys())

    def test_prepare_only_null_judgments_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/'forms';report=review.prepare('A',out)
            self.assertEqual(report['actual_human_judgments'],0)
            form=review.read(out/'SUBMISSION_TEMPLATE.json')
            self.assertEqual(len(form['annotations']),1152)
            for a in form['annotations']:
                self.assertTrue(all(v is None for k,v in a.items() if k not in ('opaque_id','evidence')))
                self.assertEqual(a['evidence'],[])
            with self.assertRaises(ValueError):review.validate(form,'A')
            with self.assertRaises(FileExistsError):review.prepare('A',out)

    def test_import_rejects_original_pending_form_without_creating_archive(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/'not-a-human-submission'
            with self.assertRaises(ValueError):
                review.import_submission(review.DATA/'REVIEW_SUBMISSION_TEMPLATE_A.json','A',out)
            self.assertFalse(out.exists())

    def test_evidence_uses_exact_half_open_character_positions(self):
        _,items=review.packet('A');item=next(iter(items.values()))
        span={'message_index':0,'start':0,'end':5,'text':item['messages'][0]['content'][:5],'purpose':'authority'}
        review.evidence(span,item['messages'])
        bad=dict(span,text='NOT THE SOURCE')
        with self.assertRaises(ValueError):review.evidence(bad,item['messages'])
        with self.assertRaises(ValueError):review.evidence(dict(span,start=True),item['messages'])

    def test_utc_and_date_validation(self):
        review.utc('2026-01-01T00:00:00Z')
        for bad in (None,'2026-01-01T00:00:00','2026-01-01T05:30:00+05:30','not-a-time'):
            with self.assertRaises(ValueError):review.utc(bad)

    def test_agreement_math_on_abstract_symbols_not_human_ratings(self):
        result=review.agreement(['x','x','y','y'],['x','y','x','y'])
        self.assertEqual(result['raw_agreement'],.5);self.assertEqual(result['kappa'],0)
        self.assertIsNone(review.agreement(['x'],['x'])['kappa'])
        with self.assertRaises(ValueError):review.agreement([],[])

    def test_opaque_ids_are_not_annotation_disagreements(self):
        blank={k:None for k in review.FIELDS}
        self.assertFalse(review.annotation_differs(dict(blank,opaque_id='slotA'),dict(blank,opaque_id='slotB')))

    def test_duplicate_json_fields_are_rejected(self):
        with self.assertRaises(ValueError):review.parse('{"status":null,"status":null}')


class ProspectivePowerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec=importlib.util.spec_from_file_location('power_readiness',HERE/'power_readiness.py')
        cls.module=importlib.util.module_from_spec(spec);spec.loader.exec_module(cls.module)

    def test_true_effect_at_point_threshold_is_not_80pct_power(self):
        result=self.module.scalar(800,.30,.10,.10)
        self.assertAlmostEqual(result['approximate_gate_power'],.5)

    def test_frozen_graph_and_budget_arithmetic(self):
        result=self.module.calculate()
        self.assertEqual(result['scenario_families'],800);self.assertEqual(result['test_blocks'],48)
        self.assertEqual(result['weighted_block_size'],20)
        self.assertEqual(result['budget']['V2_locked_test'],96000)
        self.assertEqual(result['budget']['analogous_primary_schedule'],109056)
        self.assertFalse(result['budget']['neural_execution_authorized'])
        self.assertFalse(result['independent_or_exchangeable_units_established'])

    def test_bounded_joint_power_does_not_assume_independence(self):
        for row in self.module.calculate()['table']:
            low,high=row['joint18_nonprobe_power_bounds_under_marginal_normal_approximations']
            self.assertLessEqual(0,low);self.assertLessEqual(low,high);self.assertLessEqual(high,1)


if __name__=='__main__':unittest.main()
