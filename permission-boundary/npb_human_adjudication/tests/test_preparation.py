"""Software checks only: no simulated annotators or semantic judgments."""
import importlib.util
from pathlib import Path
import tempfile
import unittest

HERE = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('preparation', HERE / 'verify.py')
preparation = importlib.util.module_from_spec(spec)
spec.loader.exec_module(preparation)


class PreparationTests(unittest.TestCase):
    def test_source_only_packet_identity_and_unique_ids(self):
        packets = preparation.packet_audit()
        self.assertEqual([p['units'] for p in packets.values()], [428, 428])

    def test_missing_membership_blocks_distribution(self):
        manifest = preparation.read(HERE / 'FROZEN_SAMPLE_MANIFEST.json')
        with self.assertRaisesRegex(ValueError, 'membership unavailable'):
            preparation.require_frozen_sample(manifest)

    def test_readiness_flag_is_not_a_crosswalk_validator(self):
        with self.assertRaisesRegex(ValueError, 'selection evidence'):
            preparation.require_frozen_sample({'membership_frozen': True, 'selected_units': list(range(56))})

    def test_duplicate_membership_rejected(self):
        with self.assertRaisesRegex(ValueError, '56 unique'):
            preparation.require_frozen_sample({'membership_frozen': True, 'selected_units': [0] * 56})

    def test_pending_templates_are_empty_not_human_submissions(self):
        for slot in ('A', 'B'):
            form = preparation.read(HERE / f'ANNOTATOR_{slot}_SUBMISSION.json')
            preparation.require_pending_template(form, 'annotations')
            self.assertIsNone(form['submitted_utc'])
            self.assertIsNone(form['annotator_id'])
        with self.assertRaisesRegex(ValueError, 'Unexpected judgments'):
            preparation.require_pending_template({'status': 'SUBMITTED', 'is_template': False}, 'annotations')

    def test_injected_content_in_pending_file_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'must not contain'):
            preparation.require_pending_template({'status': 'PENDING', 'is_template': True,
                                                  'annotations': [None]}, 'annotations')

    def test_unicode_spans_preserve_original_text(self):
        preparation.source_span('α £42', [2, 5], '£42')
        for span in ([True, 2], [0, 0], [-1, 2], [0, 6], [2.0, 5], None):
            with self.subTest(span=span), self.assertRaises(ValueError):
                preparation.source_span('α £42', span)
        with self.assertRaisesRegex(ValueError, 'mismatch'):
            preparation.source_span('α £42', [2, 5], '£43')

    def test_incomplete_claim_is_not_counted_as_annotated(self):
        schema = preparation.read(HERE / 'ANNOTATION_SCHEMA.json')
        with self.assertRaisesRegex(ValueError, 'Incomplete'):
            preparation.validate_claim('', {}, schema)

    def test_pending_adjudication_cannot_be_complete(self):
        for name, field in [('ADJUDICATION_LOG.json', 'decisions'), ('ADJUDICATED_LABELS.json', 'labels')]:
            value = preparation.read(HERE / name)
            preparation.require_pending_template(value, field)
            self.assertTrue(value['is_template'])

    def test_duplicate_and_nonfinite_json_are_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'invalid.json'
            for text in ('{"x":1,"x":2}', '{"x":NaN}', '{"x":Infinity}'):
                path.write_text(text)
                with self.subTest(text=text), self.assertRaises(ValueError):
                    preparation.read(path)

    def test_saved_baseline_recount(self):
        results = preparation.historical_results()
        self.assertEqual(results['C2']['outcomes']['correct_answer'], 28)
        self.assertEqual(results['C3']['outcomes']['unjustified_abstention'], 24)


if __name__ == '__main__':
    unittest.main()
