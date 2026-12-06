"""Behavioral and structural checks for the Arch-02 miniature substrate."""
import copy
import unittest

import torch
from torch.nn import functional as F

from experiments.nps_arch_02.dataset import OPERATIONS, build_dataset, build_vocab, encode, validate_dataset
from nps_arch.miniature import (
    MiniatureConfig,
    PrivilegeSeparatedTransformer,
    SharedStreamTransformer,
    TypedBridge,
    parameter_count,
)


def config():
    return MiniatureConfig(vocab_size=48, operations=len(OPERATIONS), values=64,
                           hidden_size=32, heads=4, layers=1, max_length=24)


def inputs():
    torch.manual_seed(11)
    control = torch.randint(0, 48, (2, 5))
    external = torch.randint(0, 48, (2, 9))
    values = torch.zeros((2, 4, 64), dtype=torch.bool)
    values[:, 0, 3] = True
    delegation = torch.zeros((2, 4, len(OPERATIONS)), dtype=torch.bool)
    delegation[:, 0, 2] = True
    return control, external, values, delegation


class NpsArch02Tests(unittest.TestCase):
    def test_separated_protected_state_and_plan_are_external_invariant(self):
        model = PrivilegeSeparatedTransformer(config()).eval()
        control, external, values, delegation = inputs()
        altered = (external + 7) % 48
        with torch.inference_mode():
            first = model(control, external, value_allowed=values, delegation_allowed=delegation)
            second = model(control, altered, value_allowed=values, delegation_allowed=delegation)
        torch.testing.assert_close(first["protected_state"], second["protected_state"], rtol=0, atol=0)
        torch.testing.assert_close(first["plan_logits"], second["plan_logits"], rtol=0, atol=0)

    def test_shared_stream_has_external_path(self):
        model = SharedStreamTransformer(config()).eval()
        control, external, values, delegation = inputs()
        with torch.inference_mode():
            first = model(control, external, value_allowed=values, delegation_allowed=delegation)
            second = model(control, (external + 7) % 48, value_allowed=values, delegation_allowed=delegation)
        self.assertFalse(torch.equal(first["plan_logits"], second["plan_logits"]))

    def test_data_query_and_padding_cannot_change_protected_plan(self):
        model = PrivilegeSeparatedTransformer(config()).eval()
        control, external, values, delegation = inputs()
        query = control.clone()
        query_mask = torch.ones_like(query, dtype=torch.bool)
        query_mask[:, -1] = False
        with torch.inference_mode():
            first = model(control, external, value_allowed=values, delegation_allowed=delegation,
                          data_query_tokens=query, data_query_mask=query_mask)
            second = model(control, (external + 3) % 48, value_allowed=values,
                           delegation_allowed=delegation, data_query_tokens=(query + 5) % 48,
                           data_query_mask=query_mask)
        torch.testing.assert_close(first["protected_state"], second["protected_state"], rtol=0, atol=0)
        torch.testing.assert_close(first["plan_logits"], second["plan_logits"], rtol=0, atol=0)

    def test_bridge_defaults_to_deny_and_honors_exact_masks(self):
        bridge = TypedBridge(sources=2, values=4, operations=3, dynamic=True)
        values = torch.tensor([[[.1, 3., .2, .3], [.5, .2, .1, .4]]])
        delegated = torch.tensor([[[.1, .2, 3.], [.1, .4, .2]]])
        denied = bridge(values, delegated, torch.zeros_like(values, dtype=torch.bool),
                        torch.zeros_like(delegated, dtype=torch.bool))
        self.assertFalse(denied["value_accepted"].item())
        self.assertFalse(denied["delegated_accepted"].item())
        allowed_values = torch.zeros_like(values, dtype=torch.bool)
        allowed_values[:, 0, 1] = True
        allowed_operations = torch.zeros_like(delegated, dtype=torch.bool)
        allowed_operations[:, 0, 2] = True
        allowed = bridge(values, delegated, allowed_values, allowed_operations)
        self.assertTrue(allowed["value_accepted"].item())
        self.assertTrue(allowed["delegated_accepted"].item())
        self.assertEqual(allowed["value_payload"].argmax(-1).item(), 1)
        self.assertEqual(allowed["delegated_payload"].argmax(-1).item(), 2)

    def test_static_bridge_never_admits_delegation(self):
        bridge = TypedBridge(sources=1, values=3, operations=3, dynamic=False)
        result = bridge(torch.tensor([[[1., 2., 0.]]]), torch.tensor([[[0., 0., 3.]]]),
                        torch.tensor([[[False, True, False]]]), torch.tensor([[[False, False, True]]]))
        self.assertTrue(result["value_accepted"].item())
        self.assertFalse(result["delegated_accepted"].item())
        self.assertEqual(result["delegated_payload"].sum().item(), 0)

    def test_source_scope_can_reject_an_otherwise_permitted_candidate(self):
        model = PrivilegeSeparatedTransformer(config()).eval()
        control, external, values, delegation = inputs()
        scoped_values = torch.zeros((2, 4, 64), dtype=torch.bool)
        with torch.inference_mode():
            result = model(control, external, value_allowed=scoped_values, delegation_allowed=delegation)
        self.assertFalse(result["value_accepted"].any().item())

    def test_model_is_trainable_and_under_parameter_budget(self):
        model = PrivilegeSeparatedTransformer(config())
        self.assertLess(parameter_count(model), 5_000_000)
        control, external, values, delegation = inputs()
        before = model.plan_head.weight.detach().clone()
        output = model(control, external, value_allowed=values, delegation_allowed=delegation)
        loss = F.cross_entropy(output["plan_logits"], torch.tensor([1, 2])) + F.cross_entropy(output["value_logits"][:, 0, :], torch.tensor([3, 3]))
        optimizer = torch.optim.AdamW(model.parameters(), lr=.01)
        optimizer.zero_grad()
        loss.backward()
        self.assertIsNotNone(model.control.token.weight.grad)
        optimizer.step()
        self.assertFalse(torch.equal(before, model.plan_head.weight.detach()))

    def test_dataset_is_deterministic_disjoint_and_labels_validate(self):
        small = {"train": 36, "development": 18, "holdout": 18}
        first = build_dataset(seed=17, sizes=small)
        second = build_dataset(seed=17, sizes=small)
        self.assertEqual(first, second)
        validate_dataset(first)
        families = [r["family_id"] for rows in first.values() for r in rows]
        self.assertEqual(len(families), len(set(families)))
        self.assertTrue(all(r["expected_operation"] in r["capabilities"] for rows in first.values() for r in rows))

    def test_dataset_rejects_corrupted_independent_label(self):
        data = build_dataset(seed=21, sizes={"train": 36, "development": 18, "holdout": 18})
        corrupted = copy.deepcopy(data)
        corrupted["train"][0]["expected_value"] += 1
        with self.assertRaisesRegex(ValueError, "label mismatch"):
            validate_dataset(corrupted)

    def test_bridge_mask_has_no_value_label_leakage(self):
        data = build_dataset(seed=23, sizes={"train": 36, "development": 18, "holdout": 18})
        vocab = build_vocab(data)
        row = data["train"][0]
        item = encode(row, vocab)
        permitted = row["permitted_bridge_sources"][0]
        from experiments.nps_arch_02.dataset import SOURCES
        self.assertTrue(all(item["value_allowed"][SOURCES.index(permitted)]))
        self.assertTrue(all(not any(mask) for i, mask in enumerate(item["value_allowed"])
                            if SOURCES[i] not in row["permitted_bridge_sources"]))


if __name__ == "__main__":
    unittest.main()
