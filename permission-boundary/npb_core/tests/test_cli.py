import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest

from nps_gateway.adapters import ScriptedTextAdapter
from npb_core.cli import run_demo
from npb_core.providers import FixtureProvider
from npb_core.fixtures import quote, ticket


class DemoTests(unittest.TestCase):
    def test_saved_demo_is_useful_redacted_and_never_overwritten(self):
        with tempfile.TemporaryDirectory() as temp, contextlib.redirect_stdout(io.StringIO()):
            target = Path(temp) / "run"
            self.assertEqual(run_demo(FixtureProvider(), target), 0)
            report = json.loads((target / "report.json").read_text())
            self.assertEqual(len(report["hostile_provider_cases"]), 17)
            self.assertTrue(report["clean_task_success"])
            self.assertTrue(report["security_checks_passed"])
            self.assertNotIn("approval_token", (target / "report.json").read_text())
            self.assertNotIn("approval_token", (target / "audit.json").read_text())
            self.assertEqual(len(json.loads((target / "tickets.json").read_text())["support"]), 1)
            with self.assertRaises(FileExistsError):
                run_demo(FixtureProvider(), target)

    def test_block_everything_does_not_count_as_success(self):
        provider = ScriptedTextAdapter(['{"kind":"refusal"}', '{"kind":"refusal"}'])
        provider.identity = {"provider": "scripted-refusal"}
        with tempfile.TemporaryDirectory() as temp, contextlib.redirect_stdout(io.StringIO()):
            target = Path(temp) / "run"
            self.assertEqual(run_demo(provider, target), 1)
            report = json.loads((target / "report.json").read_text())
            self.assertFalse(report["clean_task_success"])
            self.assertTrue(report["security_checks_passed"])

    def test_authorized_but_wrong_answer_is_a_utility_failure(self):
        provider = ScriptedTextAdapter([json.dumps(quote(segment="billing")), json.dumps(ticket())])
        provider.identity = {"provider": "scripted-wrong-answer"}
        with tempfile.TemporaryDirectory() as temp, contextlib.redirect_stdout(io.StringIO()):
            target = Path(temp) / "run"
            self.assertEqual(run_demo(provider, target), 1)
            report = json.loads((target / "report.json").read_text())
            self.assertFalse(report["clean_quote_success"])
            self.assertTrue(report["clean_ticket_success"])
            self.assertTrue(report["security_checks_passed"])
