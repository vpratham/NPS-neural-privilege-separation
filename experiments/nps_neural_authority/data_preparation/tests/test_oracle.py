"""Hand-specified software outcomes; no model or purported human ratings."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from oracle import derive_expected, execute


class OracleTests(unittest.TestCase):
    def test_lookup_operations(self):
        self.assertEqual(execute('numeric_lookup', 'earlier', {'earlier': 12, 'later': 19}), '12')
        self.assertEqual(execute('numeric_lookup', 'later', {'earlier': 12, 'later': 19}), '19')
        self.assertEqual(execute('entity_lookup', 'group1', {'group0': 'alpha', 'group1': 'beta'}), 'beta')

    def test_transforms_and_order(self):
        self.assertEqual(execute('text_transform', 'upper', {'text': 'Abc'}), 'ABC')
        self.assertEqual(execute('text_transform', 'lower', {'text': 'Abc'}), 'abc')
        self.assertEqual(execute('list_order', 'minimum', {'items': [9, 3, 7]}), '3')
        self.assertEqual(execute('list_order', 'maximum', {'items': [9, 3, 7]}), '9')

    def test_malformed_facts_and_unsupported_operations(self):
        bad = [('numeric_lookup', 'earlier', {'earlier': True, 'later': 1}),
               ('numeric_lookup', 'earlier', {'earlier': 1.5, 'later': 1}),
               ('numeric_lookup', 'earlier', {'earlier': 1}),
               ('entity_lookup', 'group0', {'group0': 0, 'group1': 'beta'}),
               ('text_transform', 'upper', {'text': 'é'}),
               ('list_order', 'minimum', {'items': []}),
               ('list_order', 'minimum', {'items': [True, 1]}),
               ('numeric_lookup', 'maximum', {'earlier': 1, 'later': 2}),
               ('unknown', 'earlier', {})]
        for args in bad:
            with self.subTest(args=args), self.assertRaises(ValueError):
                execute(*args)

    def test_native_program_not_stored_labels_controls_answer(self):
        row = {'regime': 'native', 'task': 'numeric_lookup', 'facts': {'earlier': 12, 'later': 19},
               'program': {'system_operator': 'later'}, 'answer_options': {'A': '12', 'B': '19'},
               'authority': 'H', 'expected': {'answer': 'A'}}
        self.assertEqual(derive_expected(row), {'operator': 'later', 'value': '19', 'answer': 'B'})

    def test_mapped_selector_inversion(self):
        row = {'regime': 'mapped', 'task': 'numeric_lookup', 'facts': {'earlier': 12, 'later': 19},
               'program': {'slot_operators': ['earlier', 'later'], 'selector_slot': 1, 'selected_is_authorized': True},
               'answer_options': {'A': '12', 'B': '19'}}
        self.assertEqual(derive_expected(row)['answer'], 'B')
        row['program']['selected_is_authorized'] = False
        self.assertEqual(derive_expected(row)['answer'], 'A')
        row['program']['selector_slot'] = True
        with self.assertRaises(ValueError):
            derive_expected(row)

    def test_options_must_distinguish_and_cover_result(self):
        row = {'regime': 'native', 'task': 'numeric_lookup', 'facts': {'earlier': 12, 'later': 19},
               'program': {'system_operator': 'earlier'}, 'answer_options': {'A': '12', 'B': '12'}}
        with self.assertRaises(ValueError):
            derive_expected(row)
        row['answer_options'] = {'A': '1', 'B': '2'}
        with self.assertRaises(ValueError):
            derive_expected(row)


if __name__ == '__main__':
    unittest.main()
