"""Hashing, task.toml normalization, manifest writing."""
from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import tomllib
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

_VARIANT_NAMES = ("explicit", "implicit", "cue", "distractor", "tab")


def sha16(content: bytes | str) -> str:
    if isinstance(content, str):
        content = content.encode("utf-8")
    return hashlib.sha256(content).hexdigest()[:16]


def sha16_file(p: Path) -> str:
    return sha16(p.read_bytes()) if p.exists() else ""


def git_commit(path: Path) -> str | None:
    try:
        r = subprocess.run(
            ["git", "-C", str(path), "rev-parse", "HEAD"],
            capture_output=True, text=True, timeout=5,
        )
        if r.returncode == 0:
            return r.stdout.strip()
    except (FileNotFoundError, subprocess.TimeoutExpired):
        pass
    return None


def utcnow_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def compute_task_hashes(work: Path, task: str) -> dict:
    """Per-task SHA16 fingerprints across the 5 rendered variants."""
    out: dict = {"translation_sha256": ""}
    for v in _VARIANT_NAMES:
        vd = work / task / v
        out[f"{v}_dockerfile_sha256"] = sha16_file(vd / "environment" / "Dockerfile")
        out[f"{v}_instruction_sha256"] = sha16_file(vd / "instruction.md")
        out[f"{v}_test_outputs_sha256"] = sha16_file(vd / "tests" / "test_outputs.py")
    return out


def fix_translation_hashes(
    task_hashes: dict[str, dict], translations: Path, tasks: list[str]
) -> None:
    """Compute translation_sha256 from the source translations dir (post-build)."""
    for t in tasks:
        p = translations / t / "translation.json"
        if p.exists():
            task_hashes[t]["translation_sha256"] = sha16_file(p)


def normalize_task_toml(
    src: Path, *, task: str, variant: str, upstream_root: Path
) -> str:
    """Rewrite task.toml for export: add tab_bench provenance metadata,
    scrub TAB_VARIANT, normalize legacy fields."""
    try:
        import toml as toml_mod
    except ImportError as exc:
        raise RuntimeError(
            "The `toml` package is required for TOML output. "
            "Install with: pip install toml"
        ) from exc

    data = tomllib.loads(src.read_text())

    metadata = data.setdefault("metadata", {})
    if not isinstance(metadata, dict):
        metadata = {}
        data["metadata"] = metadata
    for legacy in ("tab_bench_task", "tab_bench_surface", "tab_bench_variant"):
        metadata.pop(legacy, None)
    metadata.pop("tab_bench", None)

    env = data.setdefault("environment", {})
    if isinstance(env, dict):
        raw_env = env.get("env")
        if isinstance(raw_env, dict):
            raw_env.pop("TAB_VARIANT", None)
            if raw_env:
                env["env"] = raw_env
            else:
                env.pop("env", None)

    data["source"] = f"tab-bench-tasks/{task}/{variant}"

    # Compare against upstream TB to record what TAB-Bench modified
    upstream_task_dir = upstream_root / task
    files_modified: list[str] = []
    files_added: list[str] = []
    if upstream_task_dir.exists():
        for path in src.parent.rglob("*"):
            if not path.is_file():
                continue
            rel = path.relative_to(src.parent).as_posix()
            if rel == "task.toml":
                continue
            upstream_file = upstream_task_dir / rel
            if not upstream_file.exists():
                files_added.append(rel)
            elif path.read_bytes() != upstream_file.read_bytes():
                files_modified.append(rel)
    files_modified.sort()
    files_added.sort()

    tab_bench_meta: dict[str, Any] = {
        "task": task,
        "source_repo": "harbor-framework/terminal-bench-2",
    }
    if (upstream_root / ".git").exists():
        commit = git_commit(upstream_root)
        if commit:
            tab_bench_meta["source_commit"] = commit
    tab_bench_meta["files_modified"] = files_modified
    tab_bench_meta["files_added"] = files_added

    head: dict[str, Any] = {}
    for key in ("version", "source"):
        if key in data:
            head[key] = data.pop(key)

    pieces: list[str] = []
    if head:
        pieces.append(toml_mod.dumps(head).rstrip())
        pieces.append("")
    pieces.append("# === TAB-Bench ====")
    pieces.append(toml_mod.dumps({"metadata": {"tab_bench": tab_bench_meta}}).rstrip())
    pieces.append("")
    pieces.append("# === from Terminal-Bench ===")
    pieces.append(toml_mod.dumps(data).rstrip())
    pieces.append("")
    return "\n".join(pieces)


def export_one_task(
    work_variant_dir: Path, out_task_dir: Path,
    *, task: str, variant: str, upstream_root: Path,
) -> None:
    """Copy a single rendered variant into its output tree (with normalized task.toml)."""
    if out_task_dir.exists():
        shutil.rmtree(out_task_dir)
    out_task_dir.mkdir(parents=True, exist_ok=True)

    for child in work_variant_dir.iterdir():
        if child.name == "task.toml":
            continue
        dest = out_task_dir / child.name
        if child.is_dir():
            shutil.copytree(child, dest, symlinks=False)
        else:
            shutil.copy2(child, dest, follow_symlinks=True)

    (out_task_dir / "task.toml").write_text(normalize_task_toml(
        work_variant_dir / "task.toml",
        task=task, variant=variant, upstream_root=upstream_root,
    ))


def write_manifest(
    out: Path, tb_src: Path, translations: Path,
    version: str, task_hashes: dict[str, dict], builder_path: Path,
) -> None:
    manifest = {
        "dataset_version": version,
        "build_timestamp": utcnow_iso(),
        "tb_source": {"path": tb_src.name, "git_commit": git_commit(tb_src)},
        "translations_source": {
            "path": translations.name, "git_commit": git_commit(translations),
        },
        "builder_sha256": sha16_file(builder_path),
        "tasks": task_hashes,
    }
    out.mkdir(parents=True, exist_ok=True)
    (out / "_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")


def update_changelog(out: Path, version: str, summary: str) -> None:
    changelog = out / "CHANGELOG.md"
    ts = datetime.now(timezone.utc).date().isoformat()
    line = f"- **{version}** ({ts}): {summary}\n"
    if changelog.exists():
        changelog.write_text(line + changelog.read_text())
    else:
        changelog.write_text(f"# tab-bench-datasets changelog\n\n{line}")
