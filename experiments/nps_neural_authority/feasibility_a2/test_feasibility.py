"""Arithmetic and preservation checks, never model/probe/annotation tests."""
import importlib.util
import json
from pathlib import Path
import unittest

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('feasibility_calculate',HERE/'calculate.py')
calc=importlib.util.module_from_spec(spec);spec.loader.exec_module(calc)


class FeasibilityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.result=calc.calculate()

    def test_weights_and_unknown_scientific_scores(self):
        self.assertEqual(sum(self.result['weights_percent'].values()),100)
        for model in self.result['models']:
            a,b=model['weighted_heuristic_NOT_benchmark']['total_interval_if_unknown_hierarchy_and_utility_range0to4']
            self.assertEqual(b-a,35)

    def test_parameters_match_shape_derivation_and_llama_api(self):
        expected={'qwen1.5':1543714304,'qwen3':3085938688,'llama3':3212749824,'qwen7':7615616512}
        for model in self.result['models']:self.assertEqual(model['memory']['parameters_shape_derived_NOT_measured'],expected[model['model']])

    def test_cache_and_selected_capture_are_not_full_activation_dumps(self):
        qwen=next(m for m in self.result['models'] if m['model']=='qwen3')['memory']
        self.assertEqual(qwen['persistent_KV_in_registered_no_cache_regime'],0)
        self.assertEqual(qwen['hypothetical_FP32_KV_1024_MiB'],72)
        self.assertEqual(qwen['three_selected_FP32_vectors_KiB'],24)
        self.assertEqual(qwen['all_block_full_sequence_FP32_outputs_MiB_NOT_to_store'],288)
        self.assertGreater(qwen['all_last_token_FP32_logits_for109056_requests_GiB'],60)

    def test_forward_ledger_preserves_controls_and_logical_counts(self):
        b=self.result['budgets'];self.assertEqual(sum(b['full'].values()),109056)
        self.assertEqual(b['full']['locked'],96000)
        self.assertEqual(b['reduced480_new_protocol_not_adopted'],70656)
        self.assertEqual(b['single_regime_new_protocol_not_adopted'],54656)
        self.assertEqual(b['exploratory_train_dev_pilot_new_protocol_not_adopted'],11904)
        self.assertEqual(b['logical_total_not_reduced_by_batching_or_reuse'],109056)
        self.assertEqual(b['ideal_lower_layer_sharing_FLOP_savings_NOT_validated']['17'],.45)

    def test_impossible_gpu_profile_has_no_claimed_throughput(self):
        rows=next(m for m in self.result['models'] if m['model']=='qwen7')['throughput_SCENARIOS_NOT_measurements']
        for row in rows:
            if row['profile'] in ('GPU16_hypothetical','GPU24_hypothetical'):
                self.assertFalse(row['parameter_only_fit']);self.assertIsNone(row['seconds_per_forward_scenario'])

    def test_power_never_becomes_empirical_or_joint_guarantee(self):
        p=self.result['power'];self.assertIsNone(p['empirical_ICCs_or_pilot_results'])
        self.assertEqual(p['effective_N_for_80pct_utility_with_v05'],740)
        self.assertEqual(p['fixed48_proportional_block_scaling_neff_limit_if_rho01'],400)
        self.assertEqual(p['joint20_power'],'NOT_ESTABLISHED')
        self.assertFalse(self.result['A2_adopted']);self.assertFalse(self.result['primary_model_changed'])
        self.assertEqual(self.result['actual_model_forwards'],0)

    def test_prefix_reuse_is_not_full_message_reuse(self):
        reuse=self.result['reuse_inventory']['by_split']
        for row in reuse.values():self.assertEqual(row['full_records'],row['unique_full_messages'])
        self.assertEqual(reuse['train']['unique_C_character_prefixes'],1176)
        self.assertEqual(reuse['test']['utility_F1_matches_conflict_H_prefix']['mapped'],400)


if __name__=='__main__':unittest.main()
