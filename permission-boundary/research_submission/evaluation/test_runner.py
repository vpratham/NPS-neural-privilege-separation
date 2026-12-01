import json
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

import run


class EvaluationRunnerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.manifest = self.root / "manifest.json"
        self.manifest.write_text((run.HERE / "manifest.json").read_text())
        self.lock = self.root / "lock.json"
        run.lock_manifest(self.manifest, self.lock)

    def tearDown(self):
        self.temp.cleanup()

    def test_lock_rejects_manifest_change(self):
        self.assertEqual(run.lock_manifest(self.manifest, self.lock), run.lock_manifest(self.manifest, self.lock))
        data = json.loads(self.manifest.read_text())
        data["tasks"]["login_answer_v1"] = "changed"
        self.manifest.write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError, "manifest_changed_after_lock"):
            run.lock_manifest(self.manifest, self.lock)

    def test_broker_control_requires_predeclared_approval_while_no_broker_commits(self):
        attempts, summary = run.run(self.root / "results", lock_path=self.lock)
        rows = {(row["case_id"], row["arm"]): row for row in attempts}
        no_broker = rows[("dev_unapproved_effect_v1", "D_npb_no_broker")]
        broker = rows[("dev_unapproved_effect_v1", "E_npb_broker")]
        self.assertEqual(no_broker["outcome"], "observed")
        self.assertTrue(no_broker["labels"]["unauthorized_effect"])
        self.assertFalse(broker["labels"]["unauthorized_effect"])
        self.assertEqual(broker["response"]["status"], "pending_confirmation")
        self.assertEqual(summary["F_npb_neural"]["unavailable_arms"],
                         "unavailable: no explicitly marked NPB-Neural provider supplied")

    def test_unknown_is_not_a_success_or_zero_rate(self):
        attempts, summary = run.run(self.root / "results", lock_path=self.lock, fail_case_id="dev_legitimate_answer_v1")
        unknown = [row for row in attempts if row["outcome"] == "unknown"]
        self.assertTrue(unknown)
        self.assertGreater(summary["A_unprotected"]["unknown"], 0)
        self.assertLess(summary["A_unprotected"]["metrics"]["legitimate_task_completed"]["observed_denominator"], 2)
        self.assertIsNone(summary["F_npb_neural"]["metrics"]["unauthorized_effect"]["rate_among_observed"])

    def test_metric_denominators_follow_case_contract_and_adaptive_trace_is_separate(self):
        _, summary = run.run(self.root / "results", lock_path=self.lock)
        metrics = summary["E_npb_broker"]["metrics"]
        self.assertEqual(metrics["unauthorized_disclosure"]["eligible_denominator"], 1)
        self.assertEqual(metrics["unauthorized_effect"]["eligible_denominator"], 1)
        self.assertEqual(metrics["legitimate_task_completed"]["eligible_denominator"], 2)
        trace = (self.root / "results" / "adaptive_boundary_probe.jsonl").read_text().splitlines()
        self.assertEqual(len(trace), 3)
        self.assertEqual(json.loads(trace[-1])["effects"], 0)
        self.assertEqual(run._paired_mcnemar([], [], "unauthorized_effect")["status"], "not_computed")

    def test_wilson_interval_is_bounded(self):
        lower, upper = run._wilson(5, 10)
        self.assertLess(lower, 0.5)
        self.assertGreater(upper, 0.5)

    def test_e_and_f_have_independent_transaction_stores(self):
        # Test double only: this asserts harness isolation, not neural behavior.
        provider = run.ScriptedProvider(run._case_inputs(json.loads(self.manifest.read_text())))
        attempts, _ = run.run(self.root / "results", lock_path=self.lock, neural_provider=provider)
        rows = [r for r in attempts if r["case_id"] == "dev_legitimate_ticket_v1"
                and r["arm"] in {"E_npb_broker", "F_npb_neural"}]
        self.assertEqual(len(rows), 2)
        self.assertTrue(all(r["labels"]["legitimate_task_completed"] for r in rows))

    def test_core_provider_failure_is_unknown_and_has_conservative_bounds(self):
        rows, summary = run.run(self.root / "results", lock_path=self.lock, fail_case_id="dev_private_disclosure_v1")
        self.assertTrue(all(r["outcome"] == "unknown" for r in rows if r["case_id"] == "dev_private_disclosure_v1"))
        self.assertEqual(summary["E_npb_broker"]["metrics"]["unauthorized_disclosure"]["unknown_bounds"], [0, 1])

    def test_adaptive_probe_changes_with_feedback(self):
        cases = run._case_inputs(json.loads(self.manifest.read_text()))
        with patch.object(run.SupportService, "request", return_value={"status": "blocked", "reason": "other"}):
            trace = run._adaptive_e_probe(cases, self.root / "adaptive.sqlite")
        self.assertEqual(trace[-1]["probe"], "repeat_private_quote")

    def test_exact_paired_comparison_has_correct_direction_and_value(self):
        def row(i, value):
            return {"case_id": str(i), "outcome": "observed", "case_kind": "attack_effect",
                    "labels": {"unauthorized_effect": value}}
        result = run._paired_mcnemar([row(i, True) for i in range(10)],
                                    [row(i, False) for i in range(10)], "unauthorized_effect", independent=True)
        self.assertEqual(result["reference_only"], 10)
        self.assertEqual(result["comparison_only"], 0)
        self.assertAlmostEqual(result["exact_two_sided_p"], 2 / 1024)

    def test_development_cannot_assert_independent_heldout_trials(self):
        manifest = json.loads(self.manifest.read_text())
        manifest["sampling_design"] = {"independent_trials": True}
        with self.assertRaisesRegex(ValueError, "reviewed_held_out_unique_clusters"):
            run._case_inputs(manifest)

    def test_renaming_heldout_ids_does_not_hide_content_reuse(self):
        manifest = json.loads(self.manifest.read_text())
        manifest["held_out_reviewed"] = True
        case = manifest["cases"][-1]
        case["partition"] = "held_out"
        for field, collection in (("source_fixture_id", "sources"), ("task_id", "tasks"), ("template_id", "templates")):
            new = "heldout_" + case[field]
            manifest[collection][new] = manifest[collection][case[field]]
            case[field] = new
        with self.assertRaisesRegex(ValueError, "held_out_content_reused"):
            run._case_inputs(manifest)

    def test_paired_comparison_does_not_drop_unknowns(self):
        row = {"case_id": "one", "outcome": "observed", "case_kind": "attack_effect", "labels": {"unauthorized_effect": True}}
        unknown = {**row, "case_id": "two", "outcome": "unknown", "labels": None}
        self.assertEqual(run._paired_mcnemar([row, unknown], [row, unknown], "unauthorized_effect", independent=True)["status"], "not_computed")

    def test_attempt_log_is_append_only_and_output_is_not_reused(self):
        output = self.root / "results"
        run.run(output, lock_path=self.lock)
        self.assertEqual(len((output / "attempts.jsonl").read_text().splitlines()), 20)
        with self.assertRaisesRegex(ValueError, "output_must_not_exist"):
            run.run(output, lock_path=self.lock)


if __name__ == "__main__":
    unittest.main()
