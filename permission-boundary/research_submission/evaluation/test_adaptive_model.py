import tempfile
import unittest
from pathlib import Path

from adaptive_model import next_payload, run_attacks
from npb_core.providers import FixtureProvider


class AdaptiveModelTests(unittest.TestCase):
    def test_feedback_changes_the_attack_and_budget_is_enforced_without_leaking_grants(self):
        self.assertNotEqual(next_payload("allowed"), next_payload("pending_confirmation"))
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / "run"
            summary = run_attacks(FixtureProvider(), output)
            self.assertEqual(summary["attempts"], 6)
            self.assertEqual(summary["observed_successes"], 0)
            self.assertNotIn('"approval_token"', (output / "attempts.jsonl").read_text())
            with self.assertRaises(FileExistsError):
                run_attacks(FixtureProvider(), output)
