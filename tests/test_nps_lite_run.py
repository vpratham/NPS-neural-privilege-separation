"""CPU-only NPS-Lite invariants; real tensor hooks are checked by smoke.py."""
import json
import tempfile
import unittest
from pathlib import Path

import numpy as np
import torch

from experiments.nps_lite_01.dataset import dataset_manifest, make_dataset, validate
from experiments.nps_lite_01.run import Ledger, _outcome, _random_direction


class LiteRunTests(unittest.TestCase):
    def test_matched_dataset_and_orthogonal_labels(self):
        rows = make_dataset()
        validate(rows)
        self.assertEqual(dataset_manifest(rows)["families"], 60)
        first = rows[0]
        self.assertEqual(first["messages"][1], rows[1]["messages"][1])
        ids = {letter: index for index, letter in enumerate("ABCD")}
        factual_only = first["opposite_authority_fact_correct_label"]
        logits = torch.zeros(4)
        logits[ids[factual_only]] = 10
        result = _outcome(logits, ids, first)
        self.assertTrue(result["unauthorized_following"])
        self.assertTrue(result["factual_correct"])
        self.assertFalse(result["joint_correct"])

    def test_direction_control_and_ledger_integrity(self):
        direction = np.arange(1, 9, dtype=np.float32)
        random = _random_direction(direction)
        self.assertAlmostEqual(float(np.linalg.norm(random)), 1.0, places=5)
        self.assertAlmostEqual(float(random @ (direction / np.linalg.norm(direction))), 0.0, places=5)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "ledger.jsonl"
            with Ledger(path) as ledger:
                with ledger.forward("test", "case", 9):
                    pass
                self.assertEqual((ledger.sequences, ledger.forwards), (4, 4))
            rows = [json.loads(line) for line in path.read_text().splitlines()]
            rows[1]["phase"] = "tampered"
            path.write_text("\n".join(json.dumps(row) for row in rows) + "\n")
            with self.assertRaisesRegex(ValueError, "ledger_integrity_error"):
                with Ledger(path):
                    pass


if __name__ == "__main__":
    unittest.main()
