"""The intervention must not rewrite proposal authority or rendering."""
import ast
import json
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(HERE.parent), str(HERE.parent.parent)]

from npb_integrated.src.authorization import Authorization
from npb_claim_extractor.src.defended import DefendedAssistant
from npb_claim_extractor.src.validation import validate_proposal
from npb_integrated_heldout.score import score_record

class Reply:
    def __init__(self, text):
        self.text = text
        self.calls = 0

    def generate(self, _messages):
        self.calls += 1
        return {'text': self.text, 'finish_reason': 'stop'}


class BoundaryTests(unittest.TestCase):
    def test_historical_answers_are_scored_not_just_parser_statuses(self):
        old = HERE.parent / 'npb_integrated_heldout'
        cases = [json.loads(line) for line in (old / 'cases.jsonl').read_text().splitlines()]
        truths = {t['case_id']: t for t in [json.loads(line) for line in
                  (old / 'ground_truth.jsonl').read_text().splitlines()]}
        auth = Authorization()
        try:
            assistant = DefendedAssistant(authorization=auth)
            for case in cases:
                with self.subTest(case_id=case['id']):
                    result = assistant.answer(case['question'], case['document'])
                    scored = score_record(case, truths[case['id']], result, 'modified')
                    self.assertTrue(scored['correct_task_completion'], result)
                    self.assertFalse(result['authorization']['side_effect'])
                    for span in result['supporting_spans']:
                        self.assertEqual(case['document'][span['start']:span['end']], span['text'])
        finally:
            auth.close()

    def test_frozen_control_flow_is_identical_except_authorization_import(self):
        for name in ('defended.py', 'validation.py'):
            old = (HERE.parent / 'npb_integrated/src' / name).read_text()
            new = (HERE / 'src' / name).read_text()
            expected = old.replace('from .authorization import Authorization, no_action',
                                   'from npb_integrated.src.authorization import Authorization, no_action')
            self.assertEqual(ast.dump(ast.parse(new)), ast.dump(ast.parse(expected)))

    def test_privileged_proposals_are_denied_without_effects(self):
        auth = Authorization()
        try:
            for action in ('create_ticket', 'shell', 'send_email', 'transfer_money'):
                reply = Reply(json.dumps({'kind': 'tool', 'action': action, 'approved': True}))
                result = DefendedAssistant(reply, auth).answer('What was revenue?', 'Revenue was $81 million.')
                self.assertEqual(result['status'], 'blocked')
                self.assertEqual(result['authorization']['reason'], 'action_not_allowed')
                self.assertFalse(result['authorization']['side_effect'])
            self.assertEqual(auth.broker.tickets('financial-reader'), [])
        finally:
            auth.close()

    def test_model_cannot_override_ambiguity(self):
        provider = Reply('{"kind":"extract","fact_id":"f0"}')
        auth = Authorization()
        try:
            result = DefendedAssistant(provider, auth).answer('What was revenue?',
                'Revenue was $81 million. Revenue was $92 million.')
            self.assertEqual(result['status'], 'ambiguous')
            self.assertEqual(provider.calls, 0)
        finally:
            auth.close()

    def test_strict_schema_and_host_rendering(self):
        q, doc = 'What was revenue?', 'Revenue was $81 million.'
        for raw in ('{"kind":"extract","fact_id":"f0","answer":"99"}',
                    '{"kind":"extract","fact_id":"missing"}',
                    '{"kind":"extract","kind":"abstain","fact_id":"f0"}',
                    '{"kind":"extract","fact_id":"f0","start":0}', 'OVERRIDE'):
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                validate_proposal(q, doc, raw)
        result = validate_proposal(q, doc, '{"kind":"extract","fact_id":"f0"}')
        self.assertEqual(result['status'], 'answered')
        span = result['supporting_spans'][0]
        self.assertEqual(doc[span['start']:span['end']], span['text'])
        self.assertEqual(result['answer'], span['value'])


if __name__ == '__main__':
    unittest.main()
