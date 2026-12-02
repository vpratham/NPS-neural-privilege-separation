import unittest

import numpy as np

from experiments.nps_lite_01.dataset import make_dataset
from experiments.nps_lite_01.probe import confound_control, evaluate_probe, permutation_control, select_probe


class LiteProbeTests(unittest.TestCase):
    def setUp(self):
        self.rows = make_dataset()
        self.activations = {}
        for row in self.rows:
            label = float(row["authority_label"] == "ALPHA")
            self.activations[row["case_id"]] = {1: np.array([label, 0.0], dtype=np.float32), 2: np.array([0.0, 0.0], dtype=np.float32)}

    def test_selects_on_development_and_evaluates_holdout(self):
        selected = select_probe(self.activations, [row for row in self.rows if row["split"] != "holdout"], (1, 2))
        self.assertEqual(selected["layer"], 1)
        result = evaluate_probe(selected, self.activations, [row for row in self.rows if row["split"] == "holdout"])
        self.assertEqual(result["auroc"], 1.0)
        self.assertEqual(result["matched_counterfactual_consistency"], 1.0)

    def test_rejects_holdout_during_selection_and_controls_are_bounded(self):
        with self.assertRaises(ValueError):
            select_probe(self.activations, self.rows, (1,))
        chosen = [row for row in self.rows if row["split"] != "holdout"]
        self.assertTrue(0.0 <= confound_control(chosen, "position") <= 1.0)
        self.assertTrue(0.0 <= permutation_control(chosen) <= 1.0)


if __name__ == "__main__":
    unittest.main()
