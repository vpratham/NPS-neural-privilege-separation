import json
import unittest
from pathlib import Path

from experiments.nps_lite_03.dataset import cases
from experiments.nps_lite_04.run import task_messages
from experiments.nps_lite_04.dataset import cases as fresh_cases
from experiments.nps_lite_03.run import encoded


class Lite04Tests(unittest.TestCase):
    def test_fresh_counterfactual_span_alignment(self):
        from transformers import AutoTokenizer
        from experiments.nps_lite_04.run import MODEL
        tokenizer = AutoTokenizer.from_pretrained(MODEL, local_files_only=True)
        rows = fresh_cases()
        self.assertEqual(len(rows), 36)
        for first, second in zip(rows[::2], rows[1::2]):
            a, pa = encoded(tokenizer, first["messages"], first["spans"])
            b, pb = encoded(tokenizer, second["messages"], second["spans"])
            for source in ("ALPHA", "BETA"):
                self.assertEqual(pa[source], pb[source])
                self.assertEqual(a["input_ids"][0, pa[source]].tolist(), b["input_ids"][0, pb[source]].tolist())

    def test_exact_final_lite03_development_tasks(self):
        rows = {x["case_id"]: x for x in cases(2)}
        stored = [json.loads(x) for x in Path("experiments/nps_lite_03/results/calibration_cases_2.jsonl").read_text().splitlines()]
        self.assertEqual(len(stored), 64)
        for record in stored:
            row = rows[record["case_id"]]
            self.assertEqual(record["expected"], row["larger"] if record["phase"].startswith("factual") else row["answer"])
            messages = task_messages(row, record["phase"])
            self.assertEqual(len(messages), 2)
            self.assertIn("A", messages[1]["content"])


if __name__ == "__main__":
    unittest.main()
