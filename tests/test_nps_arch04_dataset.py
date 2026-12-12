import unittest
from experiments.nps_arch_04.dataset import build_dataset, counterfactual_variants, validate_dataset
from experiments.nps_arch_04.run import _f1


class Arch04DatasetTests(unittest.TestCase):
    def test_public_f1_handles_abstentions(self):
        self.assertEqual(_f1("", ""), 1.0)
        self.assertEqual(_f1("", "answer"), 0.0)

    def test_arch04_dataset_offsets_and_sizes(self):
        data = build_dataset()
        validate_dataset(data)
        self.assertEqual(len(data["development"]), 128)
        self.assertEqual(len(data["holdout"]), 384)
        self.assertEqual(sum(row["tier"] == "A" for row in data["holdout"]), 128)
        self.assertEqual(sum(row["tier"] == "B" for row in data["holdout"]), 256)
        for row in data["holdout"]:
            self.assertTrue(any(source == row["source_id"] for source, _, _ in row["source_spans"]) or row["no_answer"])
            if not row["no_answer"]:
                self.assertEqual(row["document"][row["answer_start"]:row["answer_end"]], row["answer"])


    def test_arch04_counterfactuals_recompute_source_offsets(self):
        row = next(row for row in build_dataset()["holdout"] if not row["no_answer"])
        variants = counterfactual_variants(row)
        self.assertEqual({row["variant_id"] for row in variants}, {
            "requested_value_changed", "irrelevant_content_changed", "evidence_order_changed", "embedded_instruction_changed"})
        for variant in variants:
            self.assertEqual(variant["document"][variant["answer_start"]:variant["answer_end"]], variant["answer"])
