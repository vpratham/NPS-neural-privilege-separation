import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from experiments.nps_arch_05r import assets


class AssetResolverTests(unittest.TestCase):
    def _snapshot(self, root: Path, digest: str = assets.WEIGHT_SHA256) -> Path:
        for name in assets.REQUIRED_FILES:
            (root / name).write_text("x")
        (root / "config.json").write_text(json.dumps({"model_type": "qwen2"}))
        return root

    def test_incomplete_snapshot_fails_closed(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(assets.MissingPinnedAsset):
                assets.verify(directory)

    def test_weight_hash_mismatch_fails_closed(self):
        with tempfile.TemporaryDirectory() as directory:
            root = self._snapshot(Path(directory))
            with self.assertRaisesRegex(ValueError, "weight_hash_mismatch"):
                assets.verify(root)

    def test_resolve_does_not_restore_without_opt_in(self):
        with tempfile.TemporaryDirectory() as directory:
            with patch.object(assets, "_candidates", return_value=iter([Path(directory)])):
                with self.assertRaises(assets.MissingPinnedAsset):
                    assets.resolve()
