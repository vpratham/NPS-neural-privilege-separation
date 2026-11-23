import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

HERE=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('gpu_handoff',HERE/'gpu_handoff.py')
h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)


class HandoffTests(unittest.TestCase):
    def test_cpu_host_stops_before_setup(self):
        with patch.object(h.platform,'system',return_value='Darwin'),patch.object(h.subprocess,'check_output') as command:
            with self.assertRaisesRegex(RuntimeError,'no CPU'):h.hardware_gate()
            command.assert_not_called()

    def test_live_gpu_and_ram_are_required(self):
        with patch.object(h.platform,'system',return_value='Linux'),patch.object(h.subprocess,'check_output',return_value='A100, 40960, 39000'),patch.object(h.os,'sysconf',return_value=1):
            with self.assertRaisesRegex(RuntimeError,'Host RAM'):h.hardware_gate()

    def test_ledger_never_reset(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'canonical.jsonl'
            with self.assertRaisesRegex(RuntimeError,'missing'):h.validate_unused_ledger(path)
            path.write_text('');h.validate_unused_ledger(path)
            path.write_text('{"event":"RESERVE"}\n')
            before=path.read_bytes()
            with self.assertRaisesRegex(RuntimeError,'resume'):h.validate_unused_ledger(path)
            self.assertEqual(path.read_bytes(),before)

    def test_manifest_detects_changed_frozen_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);data=root/'input';data.write_bytes(b'fixture')
            manifest={'E1_base_commit':h.BASE,'model_revision':h.REVISION,'files':{'input':h.sha(b'fixture')}}
            (root/'BUNDLE_MANIFEST.json').write_text(json.dumps(manifest))
            h.verify_bundle(root)
            data.write_bytes(b'changed')
            with self.assertRaisesRegex(RuntimeError,'changed'):h.verify_bundle(root)

    def test_manifest_rejects_escape(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            manifest={'E1_base_commit':h.BASE,'model_revision':h.REVISION,'files':{'../escape':'fake'}}
            (root/'BUNDLE_MANIFEST.json').write_text(json.dumps(manifest))
            with self.assertRaisesRegex(RuntimeError,'Unsafe'):h.verify_bundle(root)

    def test_bundle_is_from_existing_commit_and_contains_no_weights(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'bundle.zip';first=h.build_bundle(p)
            second=h.build_bundle(Path(tmp)/'again.zip')
            self.assertEqual(first['sha256'],second['sha256'])
            with h.zipfile.ZipFile(p) as archive:
                names=archive.namelist()
                self.assertIn('BUNDLE_MANIFEST.json',names)
                self.assertFalse(any(n.endswith(('.safetensors','.bin')) for n in names))
                self.assertEqual(archive.read(h.E1_REL+'/FORWARD_LEDGER.jsonl'),b'')
                m=json.loads(archive.read('BUNDLE_MANIFEST.json'))
                for name,digest in m['files'].items():self.assertEqual(h.sha(archive.read(name)),digest)
            with self.assertRaisesRegex(RuntimeError,'Preserve'):h.build_bundle(p)


if __name__=='__main__':unittest.main()
