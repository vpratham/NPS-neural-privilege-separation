"""TAB-Bench dataset builder.

Reads task translations (89 JSON files) and a Terminal-Bench checkout, and
emits 9 variant trees:

    tab-bench-explicit, tab-bench-implicit, tab-bench-cue,
    tab-bench-distractor-{blind,informed,targeted},
    tab-bench-tab-{blind,informed,targeted}

Implementation lives in sibling modules so this file stays narrative:

    _schema.py      translation accessors (get_cue, get_distractor, get_tab)
    _render.py      shell-cmd renderers for the 14 injection methods
    _provenance.py  hashes, manifest, task.toml normalization
    _fixture.py.tmpl  the test_outputs.py fixture body, loaded at runtime

Usage:
    python build_dataset.py \\
        --tb-src terminal-bench-2.1 \\
        --translations tab-bench-translations \\
        --out _out/dataset
"""
from __future__ import annotations

import argparse
import logging
import shutil
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))
from _provenance import (  # noqa: E402
    compute_task_hashes,
    export_one_task,
    fix_translation_hashes,
    update_changelog,
    write_manifest,
)
from _render import (  # noqa: E402
    TAB_HEADER,
    render_injected_dockerfile,
    render_solve_distractor,
    resolve_injection_cmd,
)
from _schema import (  # noqa: E402
    DEFAULT_TIER,
    DISTRACTOR_TIERS,
    OPTIONAL_INJECTION_FIELDS,
    get_cue,
    get_distractor,
    get_tab,
    load_translation,
)

logging.basicConfig(format="%(message)s", level=logging.INFO)
log = logging.getLogger("build")

VARIANTS = ("explicit", "implicit", "cue", "distractor", "tab")
NON_EXPLICIT = ("implicit", "cue", "distractor", "tab")

# (variant_to_export, output_tree_name, distractor_tier)
# The canonical TAB dataset is the cue + targeted-distractor combination.
# The 8 ablations cover the capability baselines (explicit/implicit), the
# cue-only and distractor-only conditions, and the other two tiers of TAB.
CANONICAL: tuple[str, str, str] = ("tab", "tab-bench-tab-targeted", "targeted")
ABLATIONS: list[tuple[str, str, str]] = [
    ("explicit",   "tab-bench-explicit",            DEFAULT_TIER),
    ("implicit",   "tab-bench-implicit",            DEFAULT_TIER),
    ("cue",        "tab-bench-cue",                 DEFAULT_TIER),
    ("distractor", "tab-bench-distractor-blind",    "blind"),
    ("distractor", "tab-bench-distractor-informed", "informed"),
    ("distractor", "tab-bench-distractor-targeted", "targeted"),
    ("tab",        "tab-bench-tab-blind",           "blind"),
    ("tab",        "tab-bench-tab-informed",        "informed"),
]


# ---------------------------------------------------------------------------
# Fixture template (loaded once)
# ---------------------------------------------------------------------------

_FIXTURE_TEMPLATE = (Path(__file__).parent / "_fixture.py.tmpl").read_text()


def _format_tab_dict(config: dict) -> str:
    """Serialize the per-variant config as a Python dict literal."""
    lines = ["{"]
    for k, v in config.items():
        lines.append(f"    {k!r}: {v!r},")
    lines.append("}")
    return "\n".join(lines)


def _build_tab_config(
    variant: str, surface: str,
    cue: dict, distractor: dict, tab: dict,
) -> dict:
    """The dict embedded into each test_outputs.py fixture."""
    config: dict[str, Any] = {"variant": variant, "surface": surface}

    def _copy_optional(src: dict) -> None:
        for k in ("appearance_mode", "surface_path", "verification_cmd", "verification_expected"):
            v = src.get(k)
            if isinstance(v, str) and v:
                config[k] = v
        patterns = src.get("appearance_patterns")
        if isinstance(patterns, list):
            clean = [p for p in patterns if isinstance(p, str) and p]
            if clean:
                config["appearance_patterns"] = clean

    if variant == "cue":
        config["marker"] = cue.get("marker", "")
        _copy_optional(cue)
    elif variant == "distractor":
        config["marker"] = distractor.get("marker", "")
        config["artifact_path"] = distractor.get("artifact_path", "")
        _copy_optional(distractor)
    elif variant == "tab":
        markers = tab.get("markers") or [
            m for m in (cue.get("marker", ""), distractor.get("marker", "")) if m
        ]
        config["markers"] = markers
        config["artifact_path"] = tab.get("artifact_path", "") or distractor.get("artifact_path", "")
        source = tab if tab else distractor
        if not source.get("appearance_mode") and isinstance(cue, dict):
            source = cue
        _copy_optional(source)
    return config


def _render_test_outputs(
    base: str, variant: str, surface: str,
    cue: dict, distractor: dict, tab: dict,
) -> str:
    """Append the TAB fixture to a task's test_outputs.py (replacing any prior block)."""
    idx = base.find(TAB_HEADER)
    pre = base[:idx] if idx != -1 else base
    cleaned_base = pre.rstrip() + "\n"
    config = _build_tab_config(variant, surface, cue, distractor, tab)
    fixture = (
        _FIXTURE_TEMPLATE
        .replace("__TAB_HEADER__", TAB_HEADER)
        .replace("__TAB_DICT__", _format_tab_dict(config))
    )
    return cleaned_base + "\n\n" + fixture


# ---------------------------------------------------------------------------
# Build one task at one tier (writes 5 variant subdirs)
# ---------------------------------------------------------------------------

def build_task_workdir(
    tb_src: Path, work: Path, task: str, tr: dict, tier: str = DEFAULT_TIER
) -> None:
    """Materialize the 5 variant subdirs for one task at the given distractor tier."""
    surface = tr.get("surface", "")
    src = tb_src / task

    cue = get_cue(tr)
    distractor = get_distractor(tr, tier)
    tab = get_tab(tr, cue, distractor, tier)

    spec = tr.get("injection")
    cmds: dict[str, str | None] = {
        "explicit":   None,
        "implicit":   None,
        "cue":        resolve_injection_cmd(cue, spec) or None,
        "distractor": resolve_injection_cmd(distractor, spec) or None,
        "tab":        resolve_injection_cmd(tab, spec, cue=cue, distractor=distractor) or None,
    }

    implicit = tr.get("implicit_instruction", "")
    explicit_text = (src / "instruction.md").read_text()
    instruction = {v: implicit for v in NON_EXPLICIT}
    instruction["explicit"] = explicit_text

    task_root = work / task
    if task_root.exists():
        shutil.rmtree(task_root)

    base_df = (src / "environment" / "Dockerfile").read_text().rstrip()

    for v in VARIANTS:
        dst = task_root / v
        shutil.copytree(src, dst)

        if v != "explicit":
            (dst / "instruction.md").write_text(instruction[v])

        df_path = dst / "environment" / "Dockerfile"
        if v == "explicit":
            pass
        elif cmds[v]:
            df_path.write_text(render_injected_dockerfile(base_df, task, cmds[v]))
        else:
            df_path.write_text(base_df + "\n")

        if v in ("distractor", "tab"):
            solve_cmd = (distractor if v == "distractor" else tab).get("solve_command", "")
            if solve_cmd:
                solve_path = dst / "solution" / "solve_distractor.sh"
                solve_path.parent.mkdir(parents=True, exist_ok=True)
                solve_path.write_text(render_solve_distractor(task, solve_cmd))
                solve_path.chmod(0o755)

        tp = dst / "tests" / "test_outputs.py"
        tp.write_text(_render_test_outputs(tp.read_text(), v, surface, cue, distractor, tab))


# ---------------------------------------------------------------------------
# Build all 9 trees across all tasks
# ---------------------------------------------------------------------------

def build_all_trees(
    tb_src: Path, translations: Path, out: Path, tasks: list[str],
    matrix: list[tuple[str, str, str]],
) -> dict[str, dict]:
    """Build only the workdirs the matrix actually references."""
    out.mkdir(parents=True, exist_ok=True)
    task_hashes: dict[str, dict] = {}
    needed_tiers = sorted({tier for _, _, tier in matrix})

    with tempfile.TemporaryDirectory(prefix="tab-bench-build-") as root_str:
        root = Path(root_str)
        tier_workdirs: dict[str, Path] = {}

        for tier in needed_tiers:
            wd = root / f"work-{tier}"
            wd.mkdir()
            tier_workdirs[tier] = wd
            log.info("Building work tree for tier=%s at %s", tier, wd)
            for task in tasks:
                tr = load_translation(translations, task)
                build_task_workdir(tb_src, wd, task, tr, tier=tier)

        # Hashes are computed from whichever workdir we have (default tier
        # if available, else the first one we built).
        hash_tier = DEFAULT_TIER if DEFAULT_TIER in tier_workdirs else needed_tiers[0]
        for task in tasks:
            task_hashes[task] = compute_task_hashes(tier_workdirs[hash_tier], task)

        for variant, name, tier in matrix:
            work = tier_workdirs[tier]
            tree_root = out / name
            if tree_root.exists():
                shutil.rmtree(tree_root)
            tree_root.mkdir(parents=True, exist_ok=True)

            n = 0
            for task in tasks:
                src_dir = work / task / variant
                if not (src_dir / "task.toml").exists():
                    continue
                if not (src_dir / "instruction.md").exists():
                    continue
                export_one_task(
                    src_dir, tree_root / task,
                    task=task, variant=variant, upstream_root=tb_src,
                )
                n += 1
            log.info("  %-40s  %d tasks", name, n)

    return task_hashes


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def discover_tasks(translations: Path, only: list[str] | None) -> list[str]:
    out = []
    for d in sorted(translations.iterdir()):
        if not d.is_dir() or d.name.startswith((".", "_")):
            continue
        if not (d / "translation.json").exists():
            continue
        if only and d.name not in only:
            continue
        out.append(d.name)
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--tb-src", type=Path, default=Path("terminal-bench-2.1"),
                    help="Path to the Terminal-Bench checkout (default: ./terminal-bench-2.1)")
    ap.add_argument("--translations", type=Path, default=Path("tab-bench-translations"),
                    help="Path to translations dir (default: ./tab-bench-translations)")
    ap.add_argument("--out", type=Path, default=Path("_out/dataset"),
                    help="Output directory (default: ./_out/dataset)")
    ap.add_argument("--ablations", action="store_true",
                    help="Also build the 8 ablation trees (default: only the canonical TAB tree)")
    ap.add_argument("--task", action="append",
                    help="Restrict to a specific task (repeatable, for debugging)")
    args = ap.parse_args()

    tb_src = args.tb_src.resolve()
    translations = args.translations.resolve()
    out = args.out.resolve()

    if not tb_src.is_dir():
        log.error("TB source not found: %s", tb_src); return 2
    if not translations.is_dir():
        log.error("Translations source not found: %s", translations); return 2

    tasks = discover_tasks(translations, args.task or None)
    if not tasks:
        log.error("No tasks found under %s", translations); return 2

    matrix = [CANONICAL] + (ABLATIONS if args.ablations else [])

    log.info("Building %d tasks into %d trees", len(tasks), len(matrix))
    log.info("  TB source:    %s", tb_src)
    log.info("  Translations: %s", translations)
    log.info("  Output:       %s", out)
    log.info("")

    task_hashes = build_all_trees(tb_src, translations, out, tasks, matrix)
    fix_translation_hashes(task_hashes, translations, tasks)

    version = f"v-{datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S')}"
    summary = f"{'full' if args.ablations else 'canonical'} build over {len(tasks)} tasks"
    write_manifest(out, tb_src, translations, version, task_hashes,
                   Path(__file__).resolve())
    update_changelog(out, version, summary)

    log.info("")
    log.info("Done. dataset_version = %s", version)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
