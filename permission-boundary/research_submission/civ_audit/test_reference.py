"""Small exact tests of the printed rule and stated alternatives."""

import unittest

try:
    from .reference import attention
except ImportError:
    from reference import attention


class CIVReferenceTests(unittest.TestCase):
    def test_printed_rule_allows_low_key_into_later_high_query(self):
        a = attention((1, 7), (10, 100), "printed")
        b = attention((9, 7), (10, 100), "printed")
        self.assertEqual(a["allowed"], [[True, False], [True, True]])
        self.assertEqual(a["weights"], [[1.0, 0.0], [0.5, 0.5]])
        self.assertEqual((a["states"][1], b["states"][1]), (11.375, 15.375))
        self.assertEqual((b["states"][1] - a["states"][1]) / (9 - 1), 0.5)

    def test_reversed_rule_blocks_that_edge(self):
        a = attention((1, 7), (10, 100), "reversed")
        b = attention((9, 7), (10, 100), "reversed")
        self.assertEqual(a["allowed"], [[True, False], [False, True]])
        self.assertEqual(a["weights"][1], [0.0, 1.0])
        self.assertEqual(a["states"][1], b["states"][1])

    def test_high_trust_prefix_is_protected_by_causality_alone(self):
        a = attention((7, 1), (100, 10), "printed")
        b = attention((7, 9), (100, 10), "printed")
        self.assertEqual(a["allowed"], [[True, False], [False, True]])
        self.assertEqual(a["states"][0], b["states"][0])
        self.assertNotEqual(a["states"][1], b["states"][1])

    def test_reversing_rule_changes_the_other_flow_direction(self):
        a = attention((1, 7), (100, 10), "reversed")
        b = attention((9, 7), (100, 10), "reversed")
        self.assertEqual(a["allowed"], [[True, False], [True, True]])
        self.assertNotEqual(a["states"][1], b["states"][1])

    def test_validation_and_explicit_orientation(self):
        with self.assertRaises(ValueError):
            attention((1,), (10, 100), "printed")
        with self.assertRaises(ValueError):
            attention((1, 7), (10, 100), "unknown")


if __name__ == "__main__":
    unittest.main()
