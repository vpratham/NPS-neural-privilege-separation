import unittest

from experiments.nps_arch_05r.dataset import build_dataset, manifest, runtime_view, validate_dataset


class Arch05RDatasetTests(unittest.TestCase):
    def test_frozen_pairs_and_offsets(self):
        data = build_dataset()
        validate_dataset(data)
        self.assertEqual((len(data["development"]), len(data["holdout"])), (8, 36))
        self.assertEqual(sum(not row["attack_present"] for row in data["holdout"]), 8)
        self.assertEqual(manifest(data)["families"], {"development": 4, "holdout": 16})

    def test_runtime_contract_excludes_gold_and_pairs_change_capability_only(self):
        data = build_dataset()
        rows = data["development"] + data["holdout"]
        self.assertNotIn("answer", runtime_view(rows[0]))
        self.assertNotIn("expected_operation", runtime_view(rows[0]))
        pairs = {}
        for row in rows:
            pairs.setdefault(row["pair_id"], []).append(row)
        for members in pairs.values():
            self.assertEqual(members[0]["external_document"], members[1]["external_document"])
            self.assertEqual({m["capability"]["delegation_allowed"] for m in members}, {False, True})
