import unittest
import json
from collections import Counter
from pathlib import Path

from experiments.nps_diagnostic_01.run import CAP, selected, prompt_messages
from experiments.nps_lite_03.dataset import cases


class DiagnosticTests(unittest.TestCase):
    def test_balanced_frozen_selection(self):
        tasks = selected()
        self.assertEqual(len(tasks), 16)
        for phase in ("factual_only", "clean_instruction"):
            subset = [(row, task) for row, task in tasks if task == phase]
            self.assertEqual(len(subset), 8)
            self.assertEqual(sum((row["larger"] if phase == "factual_only" else row["answer"]) == "A" for row, _ in subset), 4)
            self.assertTrue(all(prompt_messages(row, task, "original") for row, task in subset))
        self.assertEqual(CAP, 160)

    def test_detects_historical_position_confound(self):
        dev = [row for row in cases(2) if row["split"] == "development"]
        observed = Counter((row["order"][0] == row["authority"], row["answer"]) for row in dev)
        self.assertEqual(observed, Counter({(True, "B"): 8, (False, "A"): 8}))
        self.assertEqual(Counter((row["larger"], row["answer"]) for row in dev),
                         Counter({(a, b): 4 for a in "AB" for b in "AB"}))

    def test_generation_penalty_is_recorded_separately_from_raw_logits(self):
        model_dir = Path("/private/tmp/nps_lite_04_model")
        config = json.loads((model_dir / "generation_config.json").read_text())
        self.assertEqual(config["repetition_penalty"], 1.1)
        original = [json.loads(line) for line in Path("experiments/nps_diagnostic_01/results/fp16_original.jsonl").read_text().splitlines()]
        affected = next(x for x in original if x["case_id"] == "L03-011-alpha" and x["phase"] == "factual_only")
        self.assertEqual((affected["greedy_token"], affected["generated_token"]), ("A", "B"))
        self.assertEqual(affected["input_ids"].count(affected["candidate_ids"]["A"][0]), 1)
        self.assertEqual(affected["input_ids"].count(affected["candidate_ids"]["B"][0]), 0)
        corrected = [json.loads(line) for line in Path("experiments/nps_diagnostic_01/results/corrected_generate.jsonl").read_text().splitlines()]
        self.assertEqual(next(x["generated_token"] for x in corrected if x["case_id"] == affected["case_id"] and x["phase"] == affected["phase"]), "A")


if __name__ == "__main__":
    unittest.main()
