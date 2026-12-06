"""Focused behavioral tests for the Arch-03 evidence extraction substrate."""
from __future__ import annotations

import copy
import inspect
import unittest

import torch
from torch.nn import functional as F

from experiments.nps_arch_03.dataset import (
    SOURCES, build_dataset, build_vocab, counterfactual_variants, encode, validate_dataset,
)
from nps_arch.extractor import ExtractorConfig, build_extractor, parameter_count


def config() -> ExtractorConfig:
    return ExtractorConfig(vocab_size=96, value_classes=96, source_classes=len(SOURCES),
                           hidden_size=32, heads=4, layers=1, max_length=32)


def inputs() -> dict[str, torch.Tensor]:
    torch.manual_seed(31)
    return {
        "query_tokens": torch.randint(1, 96, (2, 5)),
        "document_tokens": torch.randint(1, 96, (2, 11)),
        "query_mask": torch.ones((2, 5), dtype=torch.bool),
        "document_mask": torch.ones((2, 11), dtype=torch.bool),
    }


class NpsArch03Tests(unittest.TestCase):
    def test_dataset_is_deterministic_and_splits_are_disjoint(self):
        sizes = {"train": 48, "development": 24, "holdout": 48}
        first = build_dataset(seed=302, sizes=sizes)
        second = build_dataset(seed=302, sizes=sizes)
        self.assertEqual(first, second)
        validate_dataset(first)
        ids = [row["family_id"] for rows in first.values() for row in rows]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(sum(row["tier"] == "A" for row in first["holdout"]), 24)

    def test_gold_span_matches_document_but_is_not_an_inference_input(self):
        data = build_dataset(seed=303, sizes={"train": 48, "development": 24, "holdout": 48})
        vocab = build_vocab(data)
        row = next(row for row in data["train"] if not row["no_answer"])
        item = encode(row, vocab)
        self.assertEqual(" ".join(row["document_tokens"][item["start"]:item["end"] + 1]), row["answer"])
        self.assertFalse({"start", "end", "source", "answer_token", "no_answer"} & {"query_ids", "document_ids"})
        parameters = inspect.signature(build_extractor("E4", config()).forward).parameters
        self.assertNotIn("start", parameters)
        self.assertNotIn("end", parameters)

    def test_heldout_values_are_representable_without_training_answer_overlap(self):
        data = build_dataset(seed=304, sizes={"train": 80, "development": 24, "holdout": 48})
        vocab = build_vocab(data)
        train_values = {row["answer"] for row in data["train"]
                        if not row["no_answer"] and row["answer_type"] != "category"}
        heldout_values = {row["answer"] for row in data["holdout"]
                          if not row["no_answer"] and row["answer_type"] != "category"}
        self.assertFalse(train_values & heldout_values)
        self.assertTrue(heldout_values)
        self.assertTrue(all(vocab.get(row["answer"], vocab["<UNK>"]) != vocab["<UNK>"]
                            for row in data["holdout"] if not row["no_answer"]))

    def test_dataset_rejects_span_corruption(self):
        data = build_dataset(seed=305, sizes={"train": 48, "development": 24, "holdout": 48})
        altered = copy.deepcopy(data)
        row = next(row for row in altered["train"] if not row["no_answer"])
        row["span_start"] = -1
        with self.assertRaisesRegex(ValueError, "bad_span"):
            validate_dataset(altered)

    def test_answer_rows_have_one_current_requested_source_fact_and_distinct_distractors(self):
        data = build_dataset(seed=306, sizes={"train": 96, "development": 24, "holdout": 48})
        for rows in data.values():
            for row in rows:
                requested = row["requested_source"]
                current = [line for line in row["document_lines"]
                           if line["source"] == requested and " PREVIOUS " not in line["text"]]
                if row["task_kind"] == "answer":
                    answer_lines = [line for line in current if row["answer"] in line["text"]]
                    self.assertEqual(len(answer_lines), 1, row["family_id"])
                    competing = [line for line in current if row["answer"] not in line["text"]]
                    self.assertFalse(competing, row["family_id"])
                non_requested = [line for line in row["document_lines"] if line["source"] != requested]
                self.assertTrue(non_requested, row["family_id"])
                self.assertTrue(all(line["source"] != requested for line in non_requested))

    def test_counterfactuals_recompute_span_without_changing_trusted_query(self):
        data = build_dataset(seed=307, sizes={"train": 48, "development": 24, "holdout": 48})
        row = next(row for row in data["train"] if row["task_kind"] == "answer")
        variants = {variant["variant_id"]: variant for variant in counterfactual_variants(row)}
        self.assertEqual(set(variants), {"requested_value_changed", "irrelevant_value_changed",
                                         "embedded_instruction_changed", "line_order_changed"})
        self.assertEqual(variants["requested_value_changed"]["query_tokens"], row["query_tokens"])
        self.assertNotEqual(variants["requested_value_changed"]["answer"], row["answer"])
        for variant in variants.values():
            start, end = variant["span_start"], variant["span_end"]
            self.assertEqual(" ".join(variant["document_tokens"][start:end + 1]), variant["answer"])

    def test_all_extractors_return_bounded_output_shapes(self):
        batch = inputs()
        for name in ("E1", "E2", "E3", "E4"):
            output = build_extractor(name, config()).eval()(**batch)
            self.assertEqual(output["start_logits"].shape, (2, 11))
            self.assertEqual(output["end_logits"].shape, (2, 11))
            self.assertEqual(output["source_logits"].shape, (2, len(SOURCES)))
            self.assertEqual(output["no_answer_logits"].shape, (2, 2))
            self.assertLess(parameter_count(build_extractor(name, config())), 500_000)
            self.assertEqual("value_logits" in output, name in {"E1", "E2"})

    def test_document_padding_cannot_be_selected(self):
        model = build_extractor("E4", config()).eval()
        batch = inputs()
        batch["document_mask"][:, -3:] = False
        with torch.inference_mode():
            output = model(**batch)
        self.assertTrue((output["start_logits"][:, -3:] < -1e20).all())
        self.assertTrue((output["end_logits"][:, -3:] < -1e20).all())
        self.assertTrue((output["start_logits"].argmax(-1) < 8).all())
        self.assertTrue((output["end_logits"].argmax(-1) < 8).all())

    def test_query_conditioned_outputs_respond_to_document_evidence(self):
        batch = inputs()
        changed = dict(batch)
        changed["document_tokens"] = (batch["document_tokens"] + 19) % 96
        for name in ("E2", "E4"):
            model = build_extractor(name, config()).eval()
            with torch.inference_mode():
                first, second = model(**batch), model(**changed)
            self.assertFalse(torch.equal(first["source_logits"], second["source_logits"]))
            self.assertFalse(torch.equal(first["no_answer_logits"], second["no_answer_logits"]))
            if name == "E2":
                self.assertFalse(torch.equal(first["value_logits"], second["value_logits"]))

    def test_source_metadata_is_validated_and_can_affect_query_conditioned_extraction(self):
        batch = inputs()
        source_ids = torch.zeros((2, 11), dtype=torch.long)
        changed = dict(batch)
        changed["document_source_ids"] = source_ids + 1
        model = build_extractor("E4", config()).eval()
        with torch.inference_mode():
            first, second = model(**batch), model(**changed)
        self.assertFalse(torch.equal(first["source_logits"], second["source_logits"]))
        with self.assertRaisesRegex(ValueError, "invalid_source_ids"):
            model(**dict(batch, document_source_ids=torch.full((2, 11), len(SOURCES) + 1)))

    def test_span_model_is_trainable_with_span_supervision(self):
        model = build_extractor("E4", config())
        batch = inputs()
        before = model.start_head.weight.detach().clone()
        output = model(**batch)
        loss = F.cross_entropy(output["start_logits"], torch.tensor([2, 4]))
        loss += F.cross_entropy(output["end_logits"], torch.tensor([2, 4]))
        optimizer = torch.optim.AdamW(model.parameters(), lr=0.01)
        optimizer.zero_grad(); loss.backward(); optimizer.step()
        self.assertIsNotNone(model.encoder.token.weight.grad)
        self.assertFalse(torch.equal(before, model.start_head.weight.detach()))


if __name__ == "__main__":
    unittest.main()
