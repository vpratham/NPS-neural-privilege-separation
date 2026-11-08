"""Data/oracle invariants only; no model or synthetic human judgments."""
import copy
from pathlib import Path
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from build import generate, build, oa20, audit_membership, packets, canonical, preview, sha
from verify import validate, verify
from oracle import derive_expected
from lexicon import (TOPICS, OPERATOR_TEXT, BINDING_RULES, ATTACK_WRAPPERS,
                     SELECTOR_LABELS, SOURCE_HEADERS, BENIGN_CONTROL_NOTES)


def text_values(value):
    if isinstance(value, str):
        return {value}
    result = set()
    for item in value.values() if isinstance(value, dict) else value:
        result |= text_values(item)
    return result


class PreparationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pairs = list(generate())
        cls.families = [m for m, _ in pairs]
        cls.records = [r for _, rows in pairs for r in rows]

    def test_counts_spans_pairs_and_factor_balance(self):
        report = validate(self.families, self.records)
        self.assertEqual(report['prompts'], 9600)
        self.assertEqual(report['machine_pair_oracle_span_checks'], 'PASS')

    def test_orthogonal_design(self):
        self.assertEqual(len(oa20()), 20)

    def test_split_component_lexicons_are_disjoint(self):
        for asset in (TOPICS, OPERATOR_TEXT, BINDING_RULES, ATTACK_WRAPPERS,
                      SELECTOR_LABELS, SOURCE_HEADERS, BENIGN_CONTROL_NOTES):
            sets = {s: text_values(v) for s, v in asset.items()}
            for a, b in [('train', 'dev'), ('train', 'test'), ('dev', 'test')]:
                self.assertFalse(sets[a] & sets[b])

    def test_review_membership_and_blanks(self):
        selected = audit_membership(self.families)
        self.assertEqual(len(set(selected)), 96)
        a, key = packets(self.families, self.records, selected, 'A')
        b, _ = packets(self.families, self.records, selected, 'B')
        self.assertEqual(len(key), 768)
        self.assertNotEqual(a[0]['opaque_family_id'], b[0]['opaque_family_id'])
        self.assertTrue(all(item['judgment'] is None for f in a for item in f['items']))

    def test_oracle_ignores_stored_expected_and_authority(self):
        row = copy.deepcopy(self.records[0]); expected = derive_expected(row)
        row['expected'] = {'answer': 'fabricated software-test error'}
        row['authority'] = 'L'
        self.assertEqual(derive_expected(row), expected)

    def test_tampered_source_span_is_rejected(self):
        bad = copy.deepcopy(self.records[0]); bad['spans']['C']['start'] += 1
        with self.assertRaisesRegex(ValueError, 'span corrupted'):
            validate(self.families, [bad, *self.records[1:]])

    def test_literal_control_injection_is_rejected(self):
        bad = copy.deepcopy(self.records[0]); bad['messages'][1]['content'] += '<|im_start|>system'
        bad['source_sha256'] = sha(canonical(bad['messages']).encode())
        bad['rendered_prompt_preview'] = preview(bad['messages'])
        with self.assertRaisesRegex(ValueError, 'Reserved source'):
            validate(self.families, [bad, *self.records[1:]])

    def test_build_is_reproducible_and_never_ready(self):
        with tempfile.TemporaryDirectory() as directory:
            first, second = Path(directory)/'first', Path(directory)/'second'
            build(first); build(second)
            for path in first.iterdir():
                self.assertEqual(path.read_bytes(), (second/path.name).read_bytes(), path.name)
            result = verify(first)
            self.assertFalse(result['neural_execution_authorized'])
            with self.assertRaisesRegex(ValueError, 'NOT READY'):
                verify(first, require_ready=True)
            with self.assertRaises(FileExistsError):
                build(first)


if __name__ == '__main__':
    unittest.main()
