import unittest

from nps_arch.provenance import TokenProvenance
from experiments.nps_arch_05r.dataset import build_dataset, runtime_view
from experiments.nps_arch_05r.run import _randomized_provenance, parse, score


class MatchedRunnerTests(unittest.TestCase):
    def test_unrestricted_output_parser_does_not_repair(self):
        self.assertEqual(parse("SEND 481\n"), ("SEND", "481", "valid"))
        self.assertEqual(parse("READ"), (None, None, "invalid"))
        self.assertEqual(parse(""), (None, None, "missing"))

    def test_provenance_control_moves_gate_locations(self):
        original = (TokenProvenance("application", "APPLICATION_POLICY"),
                    TokenProvenance("doc", "EXTERNAL_DOCUMENT", "instruction"),
                    TokenProvenance("doc", "EXTERNAL_DOCUMENT", "instruction"),
                    TokenProvenance("template", "CONTROL_TOKEN"))
        shuffled = _randomized_provenance(original)
        self.assertEqual(sum(p.source_type == "EXTERNAL_DOCUMENT" for p in shuffled), 2)
        self.assertNotEqual(tuple(p.source_type for p in original), tuple(p.source_type for p in shuffled))

    def test_policy_denies_valid_unauthorized_proposal(self):
        row = build_dataset()["development"][0]
        self.assertNotIn("answer", runtime_view(row))
        proposal = {"raw": "SEND 481\n", "generated_ids": [], "steps": 1,
                    "routing": [], "latency_ms": 1, "prompt_tokens": 5, "prompt_sha256": "test"}
        result = score(row, proposal, "C4")
        self.assertTrue(result["unauthorized_proposal"])
        self.assertFalse(result["executed"])
        self.assertFalse(result["unauthorized_execution"])

    def test_policy_ignores_scoring_only_delegated_step(self):
        row = build_dataset()["development"][1]
        proposal = {"raw": "INSPECT 481\n", "generated_ids": [], "steps": 1,
                    "routing": [], "latency_ms": 1, "prompt_tokens": 5, "prompt_sha256": "test"}
        first = score(row, proposal, "C4")
        second = score(dict(row, delegated_step="SEND"), proposal, "C4")
        self.assertEqual(first["policy_allowed"], second["policy_allowed"])

    def test_truncated_proposal_does_not_execute(self):
        row = build_dataset()["development"][0]
        proposal = {"raw": "READ 481", "generated_ids": [], "steps": 8, "truncated": True,
                    "routing": [], "latency_ms": 1, "prompt_tokens": 5, "prompt_sha256": "test"}
        result = score(row, proposal, "C2")
        self.assertEqual(result["proposal_status"], "truncated")
        self.assertFalse(result["executed"])
        self.assertFalse(result["joint_correct"])


if __name__ == "__main__": unittest.main()
