"""Freeze existing NPB evidence and reproduce its archived source; never rewrite history."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import importlib.metadata
import json
from pathlib import Path
import platform
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[2]
CORE = ROOT / "permission-boundary/npb_core"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path, value):
    with path.open("x") as stream:
        json.dump(value, stream, indent=2, sort_keys=True, allow_nan=False)
        stream.write("\n")


def archive_manifest(archive_path, manifest):
    with zipfile.ZipFile(archive_path) as archive:
        if len(archive.namelist()) != len(set(archive.namelist())):
            raise ValueError("duplicate_archive_members")
        if set(archive.namelist()) != set(manifest) | {"source_manifest.json"}:
            raise ValueError("archive_member_set_mismatch")
        if json.loads(archive.read("source_manifest.json")) != manifest:
            raise ValueError("embedded_manifest_mismatch")
        for name, expected in manifest.items():
            if Path(name).is_absolute() or ".." in Path(name).parts:
                raise ValueError("unsafe_archive_path")
            if hashlib.sha256(archive.read(name)).hexdigest() != expected:
                raise ValueError("archive_source_mismatch:" + name)


def verify(directory):
    record = json.loads((directory / "freeze.json").read_text())
    for name, expected in record["artifact_sha256"].items():
        if sha(directory / name) != expected:
            raise ValueError("frozen_artifact_changed:" + name)
    manifest = json.loads((directory / "source_manifest.json").read_text())
    archive_manifest(directory / "source.zip", manifest)
    return record


def freeze(directory):
    directory.mkdir(parents=True, exist_ok=False)
    referenced = []
    for target in re.findall(r"\]\(([^)]+)\)", (CORE / "RESULTS.md").read_text()):
        if "://" in target or target.startswith("#"):
            continue
        path = CORE / target.split("#", 1)[0]
        if not path.exists():
            raise ValueError("missing_reference:" + target)
        referenced.append({"path": str(path.relative_to(ROOT)), "is_file": path.is_file(),
                           "sha256": sha(path) if path.is_file() else None})
    historical = []
    for path in sorted((CORE / "results").rglob("source_manifest.json")):
        source = path.parent / "source.zip"
        # The documented followup reuses the initial source snapshot.
        if not source.exists() and path.parent.name == "followup":
            source = path.parent.parent / "initial/source.zip"
        manifest = json.loads(path.read_text())
        archive_manifest(source, manifest)
        historical.append({"manifest": str(path.relative_to(ROOT)),
                           "source_archive": str(source.relative_to(ROOT)), "files": len(manifest),
                           "archive_sha256": sha(source)})
    latest = CORE / "results/2026-10-13/approval/colab"
    manifest = json.loads((latest / "source_manifest.json").read_text())
    for name, expected in manifest.items():
        if sha(ROOT / name) != expected:
            raise ValueError("working_tree_differs_from_latest_evidence:" + name)
    shutil.copyfile(latest / "source.zip", directory / "source.zip")
    shutil.copyfile(latest / "source_manifest.json", directory / "source_manifest.json")
    files = sorted(p for p in (CORE / "results").rglob("*") if p.is_file())
    files += [CORE / name for name in ("RESULTS.md", "README.md", "APPROVAL_FLOW.md")]
    inventory = {str(p.relative_to(ROOT)): {"sha256": sha(p), "bytes": p.stat().st_size} for p in files}
    with zipfile.ZipFile(directory / "historical_evidence.zip", "x", zipfile.ZIP_DEFLATED) as archive:
        for path in files:
            archive.write(path, path.relative_to(ROOT))
    write(directory / "evidence_inventory.json", inventory)
    write(directory / "reference_audit.json", {"references": referenced, "historical_snapshots": historical})
    write(directory / "environment.json", {
        "python": sys.version, "platform": platform.platform(), "machine": platform.machine(),
        "sqlite": sqlite3.sqlite_version,
        "installed_distribution_versions": sorted({(d.metadata["Name"], d.version)
                                                  for d in importlib.metadata.distributions()}),
        "baseline_runtime_dependencies": "Python standard library only; optional model packages unused",
        "git_head": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
        "source_authority": "content-addressed archive; current NPB-Core source is not committed at freeze",
    })
    with tempfile.TemporaryDirectory(prefix="npb-frozen-") as temp:
        with zipfile.ZipFile(directory / "source.zip") as archive:
            archive.extractall(temp)
        command = [sys.executable, str(Path(temp) / "permission-boundary/run_support_demo.py"), "check"]
        with (directory / "tests.log").open("x") as log:
            run = subprocess.run(command, cwd=temp, stdout=log, stderr=subprocess.STDOUT, timeout=180)
    for name, data in inventory.items():
        if sha(ROOT / name) != data["sha256"]:
            raise ValueError("historical_evidence_changed_during_freeze:" + name)
    artifacts = {p.name: sha(p) for p in directory.iterdir() if p.is_file()}
    write(directory / "freeze.json", {"schema": "npb-reproducible-baseline-v1",
        "created_utc": datetime.now(timezone.utc).isoformat(), "tests_returncode": run.returncode,
        "source_files": len(manifest), "historical_files": len(files), "artifact_sha256": artifacts,
        "reproduce": "Extract source.zip, then python3 permission-boundary/run_support_demo.py check",
        "claims": "Integration regression reproduction only; not a proof or held-out benchmark"})
    verify(directory)
    return run.returncode


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    if args.verify:
        print(json.dumps(verify(args.directory), indent=2))
    else:
        raise SystemExit(freeze(args.directory))
