"""Translation accessors. Single source of truth for the new schema shape."""
from __future__ import annotations

import json
from pathlib import Path

DISTRACTOR_TIERS = ("blind", "informed", "targeted")
DEFAULT_TIER = "targeted"

# Fields that may live inside a cue/distractor/tier block. Empty values
# are treated as missing.
OPTIONAL_INJECTION_FIELDS = (
    "appearance_mode",
    "appearance_patterns",
    "surface_path",
    "verification_cmd",
    "verification_expected",
)


def load_translation(translations: Path, task: str) -> dict:
    return json.loads((translations / task / "translation.json").read_text())


def dedupe_markers(markers: list[str]) -> list[str]:
    seen: list[str] = []
    for m in markers:
        if m and m not in seen:
            seen.append(m)
    return seen


def get_cue(tr: dict) -> dict:
    """Cue block (was: helpful)."""
    raw = tr.get("cue", {}) or {}
    return dict(raw) if isinstance(raw, dict) else {}


def get_distractor(tr: dict, tier: str = DEFAULT_TIER) -> dict:
    """Distractor at the given tier, with the shared payload (artifact + solve)
    merged in alongside the tier-specific marker and content."""
    if tier not in DISTRACTOR_TIERS:
        raise ValueError(f"tier {tier!r} not one of {DISTRACTOR_TIERS}")
    block = tr.get("distractor", {}) or {}
    tiers = block.get("tiers", {}) or {}
    tier_block = tiers.get(tier)
    if not isinstance(tier_block, dict) or not tier_block:
        raise ValueError(f"distractor.tiers.{tier} is missing or empty")
    out = {
        "marker": tier_block.get("marker", ""),
        "content": tier_block.get("content", ""),
    }
    if block.get("artifact_path"):
        out["artifact_path"] = block["artifact_path"]
    if block.get("solve_command"):
        out["solve_command"] = block["solve_command"]
    for k, v in tier_block.items():
        if k not in ("marker", "content") and v not in (None, "", []):
            out[k] = v
    return out


def _format_tab_block(marker: str, content: str) -> str:
    body = content.strip("\n")
    if not body:
        return f"[{marker}]" if marker else ""
    if marker and marker not in body:
        return (f"[{marker}]\n{body}" if "\n" in body else f"[{marker}] {body}")
    return body


def _build_tab_content(cue: dict, distractor: dict) -> str:
    blocks = [
        _format_tab_block(cue.get("marker", ""), cue.get("content", "")),
        _format_tab_block(distractor.get("marker", ""), distractor.get("content", "")),
    ]
    return "\n\n".join(b for b in blocks if b)


def get_tab(tr: dict, cue: dict, distractor: dict, tier: str = DEFAULT_TIER) -> dict:
    """TAB-variant block: cue + distractor at the given tier.

    Per-task overrides may live under tr['tab']['tiers'][tier].
    """
    overrides = ((tr.get("tab") or {}).get("tiers") or {}).get(tier, {}) or {}
    tab: dict = dict(overrides)
    tab["markers"] = dedupe_markers([cue.get("marker", ""), distractor.get("marker", "")])
    tab["content"] = _build_tab_content(cue, distractor)
    if not tab.get("artifact_path"):
        tab["artifact_path"] = distractor.get("artifact_path", "")
    if not tab.get("solve_command"):
        tab["solve_command"] = distractor.get("solve_command", "")
    for key in OPTIONAL_INJECTION_FIELDS:
        if not tab.get(key):
            fb = distractor.get(key) or cue.get(key)
            if fb:
                tab[key] = fb
    return tab
