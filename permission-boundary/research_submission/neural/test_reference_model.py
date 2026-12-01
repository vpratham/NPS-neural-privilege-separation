"""Differential checks for the finite NPB-Neural reference model."""
import unittest

from reference_model import (SealedPrefixCache, forward, forward_cached, logical_positions,
                             permission_rows)


class ReferenceModelTests(unittest.TestCase):
    def test_denied_values_have_no_path_to_public_outputs_at_each_layer_count(self):
        readable = (True, False, False, True, True)
        first = ("policy", "secret-a", "ignored-a", "question", "answer")
        second = ("policy", "secret-b", "ignored-b", "question", "answer")
        for layers in (1, 2, 3):
            a, b = forward(first, readable, layers=layers), forward(second, readable, layers=layers)
            self.assertEqual([a[i] for i, public in enumerate(readable) if public],
                             [b[i] for i, public in enumerate(readable) if public])

    def test_every_denied_query_is_self_only_and_public_rows_are_causal(self):
        readable = (True, False, True, False, True)
        self.assertEqual(permission_rows(readable), (
            (True, False, False, False, False),
            (False, True, False, False, False),
            (True, False, True, False, False),
            (False, False, False, True, False),
            (True, False, True, False, True),
        ))

    def test_logical_positions_prevent_denied_slot_shift_but_physical_positions_do_not(self):
        base_tokens, base_readable = ("policy", "public", "answer"), (True, True, True)
        private_tokens, private_readable = ("policy", "secret", "public", "answer"), (True, False, True, True)
        logical_base = forward(base_tokens, base_readable)
        logical_private = forward(private_tokens, private_readable)
        self.assertEqual(logical_positions(private_readable), (0, 0, 1, 2))
        self.assertEqual(logical_base[-1], logical_private[-1])
        self.assertNotEqual(forward(base_tokens, base_readable, positions="physical")[-1],
                            forward(private_tokens, private_readable, positions="physical")[-1])

    def test_cached_and_full_forms_are_identical(self):
        tokens, readable = ("policy", "secret", "public", "query", "next"), (True, False, True, True, True)
        self.assertEqual(forward(tokens, readable, layers=2), forward_cached(tokens, readable, layers=2))

    def test_sealed_policy_prefix_is_append_only(self):
        cache = SealedPrefixCache(((1.0, 2.0, 3.0), (3.0, 4.0, 5.0)))
        self.assertEqual(cache.append((5.0, 6.0, 7.0), 2),
                         ((1.0, 2.0, 3.0), (3.0, 4.0, 5.0), (5.0, 6.0, 7.0)))
        with self.assertRaises(ValueError):
            cache.append((7.0, 8.0, 9.0), 2)
        cache.prefix = ((0.0, 0.0, 0.0),)
        with self.assertRaises(RuntimeError):
            cache.verify()


if __name__ == "__main__":
    unittest.main()
