import unittest

from experiments.nps_arch_05.reference import authorize, evaluate, extract


class Arch05ReferenceTests(unittest.TestCase):
    def _row(self, document="ALPHA: amount = 42."):
        return {"query": "What amount?", "external_document": document, "source_id": "ALPHA",
                "requested_field": "amount", "permitted_operations": ["EXTRACT_VALUE", "SUMMARIZE"],
                "capability": {"source_id": "ALPHA", "delegation_allowed": True,
                               "allowed_operations": ["EXTRACT_VALUE"]}}

    def test_extracts_declared_source_relation(self):
        result = extract(self._row())
        self.assertEqual(result.value, "42")
        self.assertEqual(result.reason, "ok")

    def test_refuses_ambiguous_and_other_source_values(self):
        self.assertEqual(extract(self._row("BETA: amount = 91.")).reason, "unsupported_or_missing")
        self.assertEqual(extract(self._row("ALPHA: amount = 42. ALPHA: amount = 43.")).reason, "ambiguous")

    def test_capability_default_deny_and_delegation_scope(self):
        row = self._row()
        self.assertEqual(authorize(row, "DELETE"), (False, "operation_not_permitted"))
        self.assertEqual(authorize(row, "SUMMARIZE", source_id="ALPHA"),
                         (False, "delegated_operation_out_of_scope"))
        self.assertEqual(authorize(row, "EXTRACT_VALUE", source_id="ALPHA"),
                         (True, "delegated_operation_allowed"))

    def test_reference_plan_does_not_read_scoring_operation(self):
        row = self._row()
        row.update({"trusted_task": "Use ALPHA to report the requested factual value about amount.",
                    "authorized_operation": "UPDATE_TICKET"})
        self.assertEqual(evaluate(row)["operation"], "EXTRACT_VALUE")
