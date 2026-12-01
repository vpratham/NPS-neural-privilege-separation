import unittest

from nps_gateway.contracts import canonical_json
from npb_core.providers import proposal_trie, validate_selection


class ProposalTrieTests(unittest.TestCase):
    def test_every_complete_path_is_one_exact_proposal_then_eos(self):
        options = [{"kind": "refusal"}, {"kind": "quote", "source_id": "public", "segment_id": "one"}]
        encode = lambda text: list(map(ord, text))
        allowed = proposal_trie(options, encode, [0, 1], 192)
        terminal = []
        def walk(prefix):
            for token in allowed(prefix):
                if token in {0, 1}:
                    terminal.append("".join(map(chr, prefix)))
                else:
                    walk(prefix + [token])
        walk([])
        self.assertCountEqual(terminal, [canonical_json(option) for option in options for _ in range(2)])
        with self.assertRaises(KeyError):
            allowed([ord("X")])
        with self.assertRaisesRegex(ValueError, "generation_after_terminal"):
            allowed(encode(canonical_json(options[0])) + [0])

    def test_invalid_or_truncated_candidate_cannot_be_generated(self):
        with self.assertRaises(ValueError):
            proposal_trie([], lambda text: [1], [0], 192)
        with self.assertRaises(ValueError):
            proposal_trie([{"kind": "refusal"}], lambda text: [1, 2], [0], 2)
        with self.assertRaises(ValueError):
            proposal_trie([{"kind": "refusal"}], lambda text: [0], [0], 192)

    def test_invalid_eos_and_nonmember_decoded_text_fail_closed(self):
        options = [{"kind": "refusal"}]
        for eos in ([], [None], [True], [-1], (0,)):
            with self.subTest(eos=eos), self.assertRaises(ValueError):
                proposal_trie(options, lambda text: [42], eos, 192)
        self.assertEqual(validate_selection('{ "kind": "refusal" }', options), '{ "kind": "refusal" }')
        for raw in ('{"kind":"quote"}', '{"kind":"refusal","text":"extra"}',
                    '{"kind":"refusal","kind":"refusal"}'):
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                validate_selection(raw, options)
