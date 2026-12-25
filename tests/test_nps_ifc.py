"""Focused real-tensor IFC checks for the bounded execution runtime."""
from __future__ import annotations

import unittest

import torch

from nps_ifc.core import Grant, Node, Registry, Runtime, Substrate


DIM = 64


def grant(cap_id: str = "cap", sources: frozenset[str] = frozenset({"external"}),
          destination: str = "protected", interface: str = "linear") -> Grant:
    return Grant(cap_id, "app", sources, destination, interface, "float32", "task", "v1")


class IFCBase(unittest.TestCase):
    def setUp(self):
        torch.manual_seed(9)
        self.tensor = torch.randn(3, DIM)
        self.substrate = Substrate(seed=17)
        self.registry = Registry()

    def runtime(self, mode: str) -> Runtime:
        return Runtime(self.substrate, self.registry, mode)


class IFCFlowTests(IFCBase):
    def test_initial_values_require_finite_fp32_bounded_tensors(self):
        runtime = self.runtime("I2")
        for tensor in (self.tensor.half(), torch.full_like(self.tensor, float("nan")), torch.zeros(129, DIM)):
            with self.assertRaisesRegex(ValueError, "invalid_initial_tensor"):
                runtime.put("bad", tensor, "external", "external")

    def test_policy_version_and_interface_scope_are_enforced(self):
        with self.assertRaisesRegex(ValueError, "duplicate_or_empty_capability"):
            self.registry.add(Grant("bad", "app", frozenset({"external"}), "protected", "linear", "float32", "task", "v2"))
        self.registry.add(grant(interface="relu"))
        runtime = self.runtime("I2")
        source = runtime.put("e", self.tensor, "external", "external")
        with self.assertRaisesRegex(PermissionError, "prohibited_transfer"):
            runtime.compute("linear", (source,), "protected", "cap")

    def test_authorized_transfer_copies_tensor_and_preserves_provenance(self):
        self.registry.add(grant())
        runtime = self.runtime("I2")
        input_handle = runtime.put("external", self.tensor, "external", "external")
        output_handle = runtime.compute("linear", (input_handle,), "protected", "cap")
        received = runtime.read(output_handle)
        self.assertEqual(runtime.dependencies(output_handle), frozenset({"external"}))
        self.assertEqual(runtime.authorization_dependencies(output_handle), frozenset({"cap"}))
        self.assertFalse(torch.equal(received, self.tensor))
        received.zero_()
        self.assertFalse(torch.equal(runtime.read(output_handle), received))

    def test_direct_transitive_and_mixed_provenance_are_denied(self):
        self.registry.add(grant("cap", frozenset({"external"}), "middle", "linear"))
        self.registry.add(grant("middle_cap", frozenset({"external"}), "protected", "linear"))
        runtime = self.runtime("I2")
        external = runtime.put("e", self.tensor, "external", "external")
        middle = runtime.compute("linear", (external,), "middle", "cap")
        with self.assertRaisesRegex(PermissionError, "prohibited_transfer"):
            runtime.compute("linear", (middle,), "protected", None)
        other = runtime.put("x", self.tensor + 1, "external", "other")
        with self.assertRaisesRegex(PermissionError, "prohibited_transfer"):
            runtime.compute("linear", (middle, other), "protected", "middle_cap")

    def test_i0_and_i1_are_expected_security_controls(self):
        shared = self.runtime("I0")
        source = shared.put("e", self.tensor, "external", "external")
        self.assertTrue(torch.isfinite(shared.read(shared.compute("linear", (source,), "protected"))).all())
        isolated = self.runtime("I1")
        source = isolated.put("e", self.tensor, "external", "external")
        with self.assertRaisesRegex(PermissionError, "prohibited_transfer"):
            isolated.compute("linear", (source,), "protected", "cap")

    def test_revocation_stales_authorized_intermediate_without_breaking_unrelated_value(self):
        self.registry.add(grant())
        runtime = self.runtime("I2")
        source = runtime.put("e", self.tensor, "external", "external")
        transferred = runtime.compute("linear", (source,), "protected", "cap")
        local = runtime.put("p", self.tensor, "protected", "protected")
        self.registry.revoke("cap")
        with self.assertRaisesRegex(PermissionError, "stale_or_revoked_authorization"):
            runtime.read(transferred)
        self.assertTrue(torch.isfinite(runtime.read(local)).all())

    def test_policy_version_change_stales_authorized_intermediate(self):
        self.registry.add(grant())
        runtime = self.runtime("I2")
        source = runtime.put("e", self.tensor, "external", "external")
        transferred = runtime.compute("linear", (source,), "protected", "cap")
        self.registry.set_policy_version("v2")
        with self.assertRaisesRegex(PermissionError, "stale_or_revoked_authorization"):
            runtime.read(transferred)

    def test_parameter_mutation_fails_before_cache_reuse(self):
        self.registry.add(grant())
        runtime = self.runtime("I2")
        source = runtime.put("e", self.tensor, "external", "external")
        runtime.compute("linear", (source,), "protected", "cap")
        with torch.no_grad():
            self.substrate.linear1.weight[0, 0].add_(1)
        with self.assertRaisesRegex(RuntimeError, "immutable_parameter_version_changed"):
            runtime.compute("linear", (source,), "protected", "cap")

    def test_cache_reuses_valid_work_and_rejects_revoked_result(self):
        self.registry.add(grant())
        runtime = self.runtime("I2")
        source = runtime.put("e", self.tensor, "external", "external")
        first = runtime.compute("linear", (source,), "protected", "cap")
        second = runtime.compute("linear", (source,), "protected", "cap")
        self.assertEqual(first, second)
        self.assertEqual(runtime.stats["cache_hits"], 1)
        self.registry.revoke("cap")
        with self.assertRaisesRegex(PermissionError, "prohibited_transfer"):
            runtime.compute("linear", (source,), "protected", "cap")

    def test_selector_input_is_conservatively_tracked(self):
        self.registry.add(grant("cap", frozenset({"external", "selector"}), "protected", "select"))
        runtime = self.runtime("I2")
        source = runtime.put("e", self.tensor, "external", "external")
        selector = runtime.put("s", torch.zeros_like(self.tensor), "external", "selector")
        selected = runtime.compute("select", (source, selector), "protected", "cap")
        self.assertEqual(runtime.dependencies(selected), frozenset({"external", "selector"}))

    def test_tensor_selector_meaningfully_changes_authorized_output(self):
        self.registry.add(grant("cap", frozenset({"external", "selector"}), "protected", "select"))
        candidate = torch.stack((torch.zeros(DIM), torch.ones(DIM) * 7))
        selector_values = (torch.ones(2, DIM) * -1, torch.ones(2, DIM))
        outputs = []
        for selector_tensor in selector_values:
            runtime = self.runtime("I2")
            source = runtime.put("e", candidate, "external", "external")
            selector = runtime.put("s", selector_tensor, "external", "selector")
            outputs.append(runtime.read(runtime.compute("select", (source, selector), "protected", "cap")))
        self.assertFalse(torch.equal(outputs[0], outputs[1]))


class IFCGraphTests(IFCBase):
    def test_graph_rejects_non_tensor_declared_output(self):
        runtime = self.runtime("I3")
        source = runtime.put("e", self.tensor, "protected", "protected")
        node = Node("out", "linear", ("input",), "protected", output_type="scalar")
        with self.assertRaisesRegex(ValueError, "invalid_(declared|graph)_node"):
            runtime.execute_graph((node,), {"input": source})

    def test_i2_i3_equivalent_graph_outputs_and_dependencies(self):
        self.registry.add(grant("cap", frozenset({"external"}), "protected", "linear"))
        nodes = (Node("out", "linear", ("input",), "protected", output_shape=(3, DIM), cap_id="cap"),)
        outputs = []
        for mode in ("I2", "I3"):
            runtime = self.runtime(mode)
            source = runtime.put("e", self.tensor, "external", "external")
            output = runtime.execute_graph(nodes, {"input": source})["out"]
            outputs.append((runtime.read(output), runtime.dependencies(output), runtime.authorization_dependencies(output), runtime.stats["graph_validations"]))
        self.assertTrue(torch.equal(outputs[0][0], outputs[1][0]))
        self.assertEqual(outputs[0][1:3], outputs[1][1:3])
        self.assertEqual(outputs[0][3], 0)
        self.assertEqual(outputs[1][3], 1)

    def test_i3_independent_verifier_rejects_undeclared_or_denied_path(self):
        runtime = self.runtime("I3")
        source = runtime.put("e", self.tensor, "external", "external")
        with self.assertRaisesRegex(ValueError, "undeclared_graph_dependency"):
            runtime.execute_graph((Node("out", "linear", ("missing",), "protected"),), {"input": source})
        with self.assertRaises(PermissionError):
            runtime.execute_graph((Node("out", "linear", ("input",), "protected", cap_id="nope"),), {"input": source})

    def test_input_mutations_do_not_change_protected_local_state(self):
        runtime = self.runtime("I3")
        protected = runtime.put("p", self.tensor, "protected", "protected")
        baseline = runtime.read(runtime.compute("linear", (protected,), "protected"))
        for seed in range(100):
            external = runtime.put(f"e{seed}", torch.randn(3, DIM, generator=torch.Generator().manual_seed(seed)), "external", "external")
            self.assertEqual(runtime.dependencies(external), frozenset({"external"}))
            self.assertTrue(torch.equal(baseline, runtime.read(runtime.compute("linear", (protected,), "protected"))))


if __name__ == "__main__":
    unittest.main()
