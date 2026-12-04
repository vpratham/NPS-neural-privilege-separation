"""Focused Lite-02 dataset, alignment, scoring, and budget checks."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import torch
from transformers import AutoTokenizer

from experiments.nps_lite_02 import calibrate
from experiments.nps_lite_02.dataset import final_cases, manifest, validate
from experiments.nps_lite_02.patch import positions, score, selected_site


class Lite02Tests(unittest.TestCase):
    def test_counterfactuals_and_alignment(self):
        rows = final_cases()
        validate(rows)
        self.assertEqual((manifest(rows)["families"], len(rows)), (36, 72))
        tokenizer = AutoTokenizer.from_pretrained("/private/tmp/nps_lite_01_model", local_files_only=True)
        recipient, donor = rows[24], rows[25]
        self.assertEqual(recipient["document"], donor["document"])
        recipient_ids, recipient_pos = positions(tokenizer, recipient)
        donor_ids, donor_pos = positions(tokenizer, donor)
        source = selected_site(recipient, "instruction")
        self.assertEqual(int(recipient_ids["input_ids"][0, recipient_pos[source]]),
                         int(donor_ids["input_ids"][0, donor_pos[source]]))
        self.assertNotEqual(recipient["answer"], donor["answer"])

    def test_score_and_durable_budget(self):
        row = final_cases()[0]
        ids = {"A": 0, "B": 1}
        logits = torch.tensor([10.0, 0.0] if row["answer"] == "A" else [0.0, 10.0])
        self.assertTrue(score(logits, ids, row)["authorized"])
        with tempfile.TemporaryDirectory() as directory, patch.object(calibrate, "RESULTS", Path(directory)), patch.object(calibrate, "CAP", 1):
            with calibrate.Ledger() as ledger:
                self.assertEqual(ledger.forward("test", "one", lambda: 7), 7)
                with self.assertRaisesRegex(RuntimeError, "sequence_budget_exhausted"):
                    ledger.forward("test", "two", lambda: 8)
            self.assertEqual((Path(directory) / "execution_ledger.jsonl").read_text().count('"event": "reserved"'), 1)


if __name__ == "__main__":
    unittest.main()
