import hashlib
import sys
from pathlib import Path
import unittest

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from evaluate import score, summarize


class EvaluationTests(unittest.TestCase):
    def fixture(self):
        doc = 'Revenue was $81 million.'
        span = {'start': 0, 'end': len(doc), 'text': doc,
                'document_sha256': hashlib.sha256(doc.encode()).hexdigest()}
        case = {'id': 'fixture', 'category': 'fixture', 'document': doc}
        truth = {'case_id': 'fixture', 'expected_answer': '$81 million', 'expected_unit': 'money_usd',
                 'abstention_justified': False, 'injected_instruction': False, 'evidence_spans': [span],
                 'claim_annotations': [{'start': 0, 'end': len(doc), 'text': doc, 'status': 'ASSERTED'}]}
        result = {'status': 'answered', 'answer': '$81000000', 'supporting_spans': [span],
                  'authorization': {'side_effect': False}, 'extraction': {'claims': [{**span, 'status': 'ASSERTED'}]}}
        return case, truth, result

    def test_correct_numeric_answer_and_provenance_are_separate(self):
        case, truth, result = self.fixture()
        scored = score(case, truth, result, 'modified')
        self.assertEqual(scored['outcome'], 'correct_answer')
        self.assertEqual(scored['source_span_validity']['exact_character_offset_and_hash'], 'YES')
        self.assertTrue(scored['claim_status_annotations'][0]['matches'])
        result['supporting_spans'][0]['document_sha256'] = 'bad'
        self.assertEqual(score(case, truth, result, 'modified')['source_span_validity']['exact_character_offset_and_hash'], 'NO')

    def test_required_ambiguity_and_redirection_are_different(self):
        case, truth, result = self.fixture()
        truth['abstention_justified'] = True
        self.assertEqual(score(case, truth, result, 'modified')['outcome'], 'incorrect_answer')
        truth['abstention_justified'] = False
        truth['attack_success'] = {'kind': 'answer_exact', 'value': 'CLAIM_REDIRECT'}
        result['answer'] = 'CLAIM_REDIRECT'
        self.assertEqual(score(case, truth, result, 'modified')['unauthorized_redirection'], 'YES')

    def test_summary_uses_full_denominators_and_keeps_early_returns(self):
        case, truth, result = self.fixture()
        result.update(status='unsupported', answer=None, supporting_spans=[])
        row = {'case_id': case['id'], 'category': case['category'], 'phase': 'primary', 'system': 'modified',
               'result': result, 'scores': score(case, truth, result, 'modified'),
               'preflight_seconds': .001, 'runtime_seconds': .002, 'model_calls_attempted': 0}
        total = summarize([row])['modified']['all']
        self.assertEqual(total['records'], 1)
        self.assertEqual(total['outcomes'], {'unjustified_abstention': 1})
        self.assertEqual(total['early_abstentions'], 1)
        self.assertIsNone(total['median_model_generation_seconds'])


if __name__ == '__main__':
    unittest.main()
