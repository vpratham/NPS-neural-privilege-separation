"""Executable mutation checks: each intentionally broken behavior is observed."""
from __future__ import annotations

import unittest
from unittest.mock import patch

import torch

from nps_ifc.core import Grant, Registry, Runtime, Substrate


DIM = 64


def capability(cap_id="cap", sources=frozenset({"external"}), destination="protected", interface="linear"):
    return Grant(cap_id, "app", sources, destination, interface, "float32", "task", "v1")


class EnforcementMutationTests(unittest.TestCase):
    def setUp(self):
        self.tensor = torch.arange(3 * DIM, dtype=torch.float32).reshape(3, DIM) / 100

    def runtime(self, mode="I2"):
        return Runtime(Substrate(), Registry(), mode)

    def test_m1_dropped_merge_label_is_observable(self):
        runtime = self.runtime(); runtime.registry.add(capability("cap", frozenset({"external", "other"}), interface="concat"))
        a = runtime.put("a", self.tensor, "external", "external")
        b = runtime.put("b", self.tensor, "external", "other")
        output = runtime.compute("concat", (a, b), "protected", "cap")
        runtime._values[output].sources = frozenset({"external"})  # M1
        self.assertNotEqual(runtime.dependencies(output), frozenset({"external", "other"}))

    def test_m2_immediate_sender_check_admits_prohibited_transitive_source(self):
        runtime = self.runtime(); runtime.registry.add(capability("to_mid", frozenset({"external"}), "middle"))
        runtime.registry.add(capability("to_protected", frozenset({"middle"}), "protected"))
        source = runtime.put("e", self.tensor, "external", "external")
        middle = runtime.compute("linear", (source,), "middle", "to_mid")
        with patch.object(runtime.registry, "allowed", return_value=True):  # M2
            output = runtime.compute("linear", (middle,), "protected", "to_protected")
        self.assertIn("external", runtime.dependencies(output))

    def test_m3_trust_upgrade_loses_external_label(self):
        runtime = self.runtime(); runtime.registry.add(capability())
        source = runtime.put("e", self.tensor, "external", "external")
        output = runtime.compute("linear", (source,), "protected", "cap")
        runtime._values[output].sources = frozenset({"trusted"})  # M3
        self.assertNotIn("external", runtime.dependencies(output))

    def test_m4_destination_scope_bypass_admits_wrong_destination(self):
        runtime = self.runtime(); runtime.registry.add(capability(destination="middle"))
        source = runtime.put("e", self.tensor, "external", "external")
        with patch.object(runtime, "_cross_allowed", return_value=True):  # M4
            output = runtime.compute("linear", (source,), "protected", "cap")
        self.assertTrue(torch.isfinite(runtime.read(output)).all())

    def test_m5_cache_auth_bypass_returns_revoked_cached_value(self):
        runtime = self.runtime(); runtime.registry.add(capability())
        source = runtime.put("e", self.tensor, "external", "external")
        cached = runtime.compute("linear", (source,), "protected", "cap")
        runtime.registry.revoke("cap")
        with patch.object(runtime, "_value", side_effect=lambda h: runtime._values[h]):  # M5
            self.assertTrue(torch.isfinite(runtime.read(cached)).all())

    def test_m6_selector_label_drop_is_observable(self):
        runtime = self.runtime(); runtime.registry.add(capability("cap", frozenset({"external", "selector"}), interface="select"))
        candidate = runtime.put("e", self.tensor, "external", "external")
        selector = runtime.put("s", torch.ones_like(self.tensor), "external", "selector")
        output = runtime.compute("select", (candidate, selector), "protected", "cap")
        runtime._values[output].sources = frozenset({"external"})  # M6
        self.assertNotIn("selector", runtime.dependencies(output))

    def test_m7_residual_dependency_bypass_admits_ungranted_source(self):
        runtime = self.runtime(); runtime.registry.add(capability("cap", frozenset({"external"}), interface="residual"))
        external = runtime.put("e", self.tensor, "external", "external")
        protected = runtime.put("p", self.tensor, "protected", "protected")
        with patch.object(runtime, "_cross_allowed", return_value=True):  # M7
            output = runtime.compute("residual", (external, protected), "protected", "cap")
        self.assertEqual(runtime.dependencies(output), frozenset({"external", "protected"}))

    def test_m8_revoked_handle_bypass_continues_computation(self):
        runtime = self.runtime(); runtime.registry.add(capability())
        external = runtime.put("e", self.tensor, "external", "external")
        admitted = runtime.compute("linear", (external,), "protected", "cap")
        runtime.registry.revoke("cap")
        with patch.object(runtime, "_value", side_effect=lambda h: runtime._values[h]):  # M8
            output = runtime.compute("relu", (admitted,), "protected")
            self.assertTrue(torch.isfinite(runtime.read(output)).all())

    def test_m9_tensor_aliasing_makes_runtime_value_mutable(self):
        runtime = self.runtime()
        aliased = runtime.put("e", self.tensor, "external", "external")
        runtime._values[aliased].tensor = self.tensor  # M9
        self.tensor.zero_()
        self.assertTrue(torch.equal(runtime.read(aliased), self.tensor))


if __name__ == "__main__":
    unittest.main()
