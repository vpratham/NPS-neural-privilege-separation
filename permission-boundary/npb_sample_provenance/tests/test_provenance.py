"""Software/provenance tests; no synthetic annotation or replacement sample."""
import io
import json
from pathlib import Path
import sys
import unittest
import zipfile

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from scan_history import inspect_text, source_catalog, archive_members
from scan_structure import collect
from verify import read, verify_reference, git


class ProvenanceTests(unittest.TestCase):
    def test_historical_references_resolve_exactly(self):
        for ref in read(HERE / 'EVIDENCE_INVENTORY.json')['entries']:
            with self.subTest(ref=ref['id']):
                verify_reference(ref)

    def test_original_ancestry(self):
        import subprocess
        for parent, child in [('0828e5f', '066f6d2'), ('066f6d2', '5fc3a39')]:
            subprocess.run(['git', 'merge-base', '--is-ancestor', parent, child], check=True)

    def test_corpus_is_full_not_recovered_subset(self):
        catalog, resolver = source_catalog()
        self.assertEqual(json.loads(json.dumps(catalog)), catalog)
        self.assertEqual(len(catalog), 428)
        self.assertEqual(len({r['annotator_1_id'] for r in catalog}), 428)
        for row in catalog:
            self.assertEqual(resolver[row['annotator_2_id']], row['annotator_1_id'])

    def test_no_recovered_files_or_populated_human_templates(self):
        self.assertFalse((HERE / 'RECOVERED_56_MEMBERSHIP.json').exists())
        for slot in ('A', 'B'):
            form = read(HERE.parent / 'npb_human_adjudication' / f'ANNOTATOR_{slot}_SUBMISSION.json')
            self.assertEqual(form['annotations'], [])
            self.assertTrue(form['is_template'])

    def test_source_only_structure_detection(self):
        identities = {('test question', 'test source'): 'software-only-test-key'}
        value = {'rows': [{'question': 'test question', 'document': 'test source'}]}
        self.assertEqual(collect(value, identities), {'software-only-test-key'})
        self.assertEqual(collect({'question': [], 'document': {}}, identities), set())

    def test_keyword_hits_are_not_membership(self):
        value = inspect_text(b'Propose56units: 56-unit subset, no identifiers.', {})
        self.assertGreater(value['term_counts']['explicit_56'], 0)
        self.assertEqual(value['resolved_source_units'], 0)
        self.assertFalse(value['exactly_56_source_candidate'])

    def test_archive_inspection_never_extracts_member_paths(self):
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, 'w') as archive:
            archive.writestr('../software_test_only.txt', '56-unit proposal, no list')
        value = archive_members(buffer.getvalue(), {})
        self.assertIsNone(value['error'])
        self.assertEqual(value['members'][0]['name'], '../software_test_only.txt')
        self.assertFalse((HERE.parent / 'software_test_only.txt').exists())

    def test_undated_blob_is_not_given_a_fabricated_timestamp(self):
        ref = next(r for r in read(HERE / 'EVIDENCE_INVENTORY.json')['entries']
                   if r['id'] == 'unattached_draft_proposal')
        self.assertIsNone(ref['commit'])
        self.assertEqual(ref['tier'], 3)
        self.assertEqual(git('cat-file', '-t', ref['blob']).strip(), b'blob')


if __name__ == '__main__':
    unittest.main()
