"""Pinned Qwen asset resolution for Arch-05R.

The resolver never downloads unless ``restore=True`` is explicitly supplied.
The known safetensors digest binds the recovered weight file to the historical
Lite-04/D01 asset manifest; tokenizer/config files are individually recorded.
"""
from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
import json
import os
from pathlib import Path
from typing import Iterable


REPOSITORY = "Qwen/Qwen2.5-1.5B-Instruct"
REVISION = "989aa7980e4cf806f80c7fef2b1adb7bc71aa306"
WEIGHT_SHA256 = "dd924a11b4c220f385b51ffa522daea7c9f3d850e31b162bb5661df483c6d3ee"
REQUIRED_FILES = ("LICENSE", "config.json", "generation_config.json", "merges.txt", "model.safetensors",
                  "tokenizer.json", "tokenizer_config.json", "vocab.json")


class MissingPinnedAsset(FileNotFoundError):
    """The exact snapshot is absent; callers may opt into official restoration."""


@dataclass(frozen=True)
class ResolvedAsset:
    path: Path
    revision: str
    files_sha256: dict[str, str]

    def manifest(self) -> dict:
        return {"repository": REPOSITORY, "revision": self.revision, "path": str(self.path),
                "weight_sha256": self.files_sha256["model.safetensors"], "files_sha256": self.files_sha256,
                "license_file_present": "LICENSE" in self.files_sha256, "offline_reusable": True}


def _digest(path: Path) -> str:
    hasher = sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            hasher.update(block)
    return hasher.hexdigest()


def _candidates(explicit_path: str | os.PathLike[str] | None, cache_dir: str | os.PathLike[str] | None) -> Iterable[Path]:
    if explicit_path:
        yield Path(explicit_path)
    project = Path(__file__).resolve().parent / ".model_cache" / "qwen"
    yield project
    cache_root = Path(cache_dir) if cache_dir else Path.home() / ".cache" / "huggingface" / "hub"
    yield cache_root / "models--Qwen--Qwen2.5-1.5B-Instruct" / "snapshots" / REVISION


def verify(path: str | os.PathLike[str]) -> ResolvedAsset:
    """Validate local required files and the historically recorded weight hash."""
    root = Path(path).expanduser().resolve()
    missing = [name for name in REQUIRED_FILES if not (root / name).is_file()]
    if missing:
        raise MissingPinnedAsset(f"pinned Qwen snapshot incomplete at {root}: missing {', '.join(missing)}")
    files = {name: _digest(root / name) for name in REQUIRED_FILES}
    if files["model.safetensors"] != WEIGHT_SHA256:
        raise ValueError("pinned_qwen_weight_hash_mismatch")
    try:
        config = json.loads((root / "config.json").read_text())
    except json.JSONDecodeError as error:
        raise ValueError("pinned_qwen_invalid_config") from error
    if config.get("model_type") != "qwen2":
        raise ValueError("pinned_qwen_wrong_model_type")
    return ResolvedAsset(root, REVISION, files)


def resolve(*, explicit_path: str | os.PathLike[str] | None = None,
            cache_dir: str | os.PathLike[str] | None = None, restore: bool = False) -> ResolvedAsset:
    """Resolve offline first; official immutable restoration is opt-in only."""
    errors = []
    for candidate in _candidates(explicit_path, cache_dir):
        try:
            return verify(candidate)
        except (MissingPinnedAsset, ValueError) as error:
            errors.append(str(error))
    if not restore:
        raise MissingPinnedAsset("; ".join(errors) +
                                 f". Restore with resolve(restore=True) from {REPOSITORY}@{REVISION}")
    from huggingface_hub import snapshot_download
    target = Path(explicit_path) if explicit_path else Path(__file__).resolve().parent / ".model_cache" / "qwen"
    snapshot_download(REPOSITORY, revision=REVISION, local_dir=str(target), allow_patterns=list(REQUIRED_FILES),
                      max_workers=1)
    return verify(target)
