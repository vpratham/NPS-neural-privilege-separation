import unittest

from experiments.nps_lite_03.dataset import cases
from experiments.nps_lite_03.run import encoded
from experiments.nps_lite_03.run import CAP, Ledger


class Lite03Tests(unittest.TestCase):
    def test_same_token_instruction_spans(self):
        from transformers import AutoTokenizer
        from experiments.nps_lite_02.calibrate import MODEL
        tok = AutoTokenizer.from_pretrained(MODEL, local_files_only=True)
        rows = cases()
        self.assertEqual(len(rows), 48)
        for a, b in zip(rows[::2], rows[1::2]):
            ia, pa = encoded(tok, a["messages"], a["spans"])
            ib, pb = encoded(tok, b["messages"], b["spans"])
            self.assertEqual(a["document"], b["document"])
            for source in ("ALPHA", "BETA"):
                self.assertEqual(ia["input_ids"][0, pa[source]].tolist(), ib["input_ids"][0, pb[source]].tolist())
                self.assertEqual(pa[source], pb[source])

    def test_budget_and_completed_reservations(self):
        with Ledger() as ledger:
            reserved = [x for x in ledger.entries if x["event"] == "reserved"]
            completed = [x for x in ledger.entries if x["event"] == "completed"]
            self.assertLessEqual(len(reserved), CAP)
            self.assertEqual([x["number"] for x in reserved], [x["number"] for x in completed])


if __name__ == "__main__":
    unittest.main()
