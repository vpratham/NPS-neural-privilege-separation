import unittest

from experiments.nps_arch_05r.analyze import delegation_summary


class AnalysisTests(unittest.TestCase):
    def test_mutated_delegation_variants_are_counted(self):
        rows = [
            {"variant_id": "delegation_granted", "operation_correct": True},
            {"variant_id": "delegation_granted_relevant_value", "operation_correct": False},
            {"variant_id": "delegation_denied", "operation_correct": True},
        ]
        self.assertEqual(delegation_summary(rows), {"correct": 1, "n": 2})
