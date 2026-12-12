import unittest
from pathlib import Path

from nps_arch.pretrained_extractor import EvidenceCandidate, PretrainedEvidenceExtractor, normalize_value


class PretrainedEvidenceTests(unittest.TestCase):
    def test_typed_normalization_copies_only_valid_primitive_values(self):
        self.assertEqual(normalize_value(" 2027-02-03 ", "date"), "2027-02-03")
        self.assertEqual(normalize_value("42.", "number"), "42")
        self.assertEqual(normalize_value("RID-12", "identifier"), "RID-12")
        self.assertIsNone(normalize_value("amount: 12", "number"))
        self.assertIsNone(normalize_value("12 dollars", "number"))

    def test_candidate_carries_application_owned_source(self):
        candidate = EvidenceCandidate("app-source", 2, 4, "42", 1.0, 1.0, 2.0, .5, 1.5, False, "42", "number")
        self.assertEqual(candidate.source_id, "app-source")
        self.assertEqual(candidate.text, "42")

    @unittest.skipUnless(Path("/private/tmp/nps_arch04_roberta/model.safetensors").exists(), "local model absent")
    def test_real_sliding_windows_keep_source_offsets(self):
        model = PretrainedEvidenceExtractor("/private/tmp/nps_arch04_roberta", max_length=64, stride=16,
                                            no_answer_threshold=-1e9)
        document = " ".join(["irrelevant context"] * 70) + " The invoice amount is 42."
        result = model.extract("What is the invoice amount?", document, "app:invoice", value_type="number")
        self.assertEqual(result.source_id, "app:invoice")
        self.assertEqual(document[result.start:result.end], result.text)
