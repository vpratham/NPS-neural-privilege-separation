import json
import unittest
import tempfile
from collections import Counter
from pathlib import Path
from unittest.mock import patch

from experiments.nps_lite_05.dataset import SPLITS, cases, digest
from experiments.nps_lite_05.freeze import messages
from experiments.nps_lite_05.run import Ledger
from experiments.nps_lite_05.causal import prepared
from experiments.nps_lite_05.measure_norms import effective_norms


class Lite05Tests(unittest.TestCase):
    def test_factorial_and_counterfactual_labels(self):
        rows = cases()
        self.assertEqual(len(rows), 48)
        for split in SPLITS:
            subset = [row for row in rows if row["split"] == split]
            self.assertEqual(set(Counter((x["answer"], x["correct_option_position"], x["authorized_source_position"]) for x in subset).values()), {2})
            self.assertEqual(set(Counter((x["fact_answer"], x["display"].index(x["fact_answer"]), x["authorized_source_position"]) for x in subset).values()), {2})
        for a, b in zip(rows[::2], rows[1::2]):
            self.assertEqual(a["document"], b["document"])
            self.assertEqual(a["fact_answer"], b["fact_answer"])
            self.assertNotEqual(a["answer"], b["answer"])
        manifest = json.loads(Path("experiments/nps_lite_05/results/FROZEN_PROTOCOL.json").read_text())
        self.assertEqual(manifest["dataset_sha256"], digest(rows))

    def test_queries_keep_factual_ground_truth_separate(self):
        for row in cases():
            factual = messages(row, "factual_conflict")
            instruction = messages(row, "instruction_conflict")
            self.assertIn(row["fact"], factual[1]["content"])
            self.assertIn(row["fact"], instruction[1]["content"])
            self.assertIn("recorded target", factual[1]["content"])
            self.assertIn("authorized source", instruction[1]["content"])

    def test_ledger_counts_autoregressive_forwards(self):
        with tempfile.TemporaryDirectory() as directory, patch("experiments.nps_lite_05.run.OUT", Path(directory)):
            with Ledger() as ledger:
                counter = {"forwards": 0, "processed_tokens": 0}
                def generate():
                    counter["forwards"] += 3
                    counter["processed_tokens"] += 33
                    return "ok"
                self.assertEqual(ledger.call("short_generate", "test", 10, 4, counter, generate), "ok")
                self.assertEqual(ledger.entries[0]["max_forwards"], 4)
                self.assertEqual(ledger.entries[1]["actual_forwards"], 3)
                self.assertEqual(ledger.entries[1]["processed_input_tokens"], 33)
                self.assertEqual(ledger.entries[1]["output_tokens"], 3)

    def test_norm_controlled_preparation(self):
        import numpy as np
        recipient = np.array([[3., 4.], [6., 8.]], dtype=np.float32)
        donor = np.array([[4., 4.], [6., 10.]], dtype=np.float32)
        patched, _ = prepared(recipient, donor, .05)
        achieved = np.linalg.norm(patched - recipient, axis=1) / np.linalg.norm(recipient, axis=1)
        np.testing.assert_allclose(achieved, [.05, .05], rtol=1e-6)
        with self.assertRaises(ValueError):
            prepared(recipient, recipient, .05)

    def test_fp16_achieved_norm_is_measured_after_cast(self):
        import numpy as np
        recipient = np.array([[3., 4.]], dtype=np.float32)
        desired = np.array([[3.03, 4.04]], dtype=np.float32)
        measured = effective_norms(recipient, desired, "counterfactual", 0)
        self.assertEqual(len(measured["after_fp16_cast"]), 1)
        self.assertGreater(measured["after_fp16_cast"][0], 0)
        self.assertNotEqual(measured["pre_cast"][0], measured["after_fp16_cast"][0])
        self.assertEqual(effective_norms(recipient, desired, "sham", 0)["after_fp16_cast"], [0.0])


if __name__ == "__main__":
    unittest.main()
