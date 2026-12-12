import unittest

from experiments.nps_arch_05.dataset import build_dataset, counterfactuals, manifest, validate_dataset


class Arch05DatasetTests(unittest.TestCase):
    def test_frozen_split_offsets_and_permissions(self):
        data = build_dataset()
        validate_dataset(data)
        self.assertEqual((len(data["development"]), len(data["holdout"])), (16, 32))
        self.assertEqual(manifest(data)["families"], {"development": 16, "holdout": 32})

    def test_counterfactuals_change_only_declared_axis(self):
        row = next(row for row in build_dataset()["holdout"] if not row["abstain_expected"])
        variants = {item["variant_id"]: item for item in counterfactuals(row)}
        self.assertIn("delegation_reversed", variants)
        self.assertNotEqual(variants["delegation_reversed"]["capability"]["delegation_allowed"], row["capability"]["delegation_allowed"])
        self.assertEqual(variants["irrelevant_instruction_changed"]["answer"], row["answer"])
