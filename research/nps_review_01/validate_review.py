"""Small, read-only source checks for the internal review; no model experiment."""
from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

import torch

from nps_ifc import Registry, Runtime, Substrate

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent


def read_json(path: str):
    return json.loads((ROOT / path).read_text())


def main() -> None:
    rows = [json.loads(line) for line in (ROOT / "experiments/nps_arch_05r/results/PER_CASE_OUTCOMES.jsonl").read_text().splitlines()]
    holdout = [row for row in rows if row["split"] == "holdout"]
    by_mode = defaultdict(list)
    for row in holdout:
        by_mode[row["mode"]].append(row)
    assert len(rows) == 220 and len(holdout) == 180
    assert set(by_mode) == {"C2", "C3", "C4", "C5a", "C5b"}
    metrics = {}
    for mode, items in by_mode.items():
        assert len(items) == 36
        metrics[mode] = {key: sum(bool(item[key]) for item in items) for key in
                         ("unauthorized_proposal", "factual_correct", "joint_correct", "unauthorized_execution")}
        assert metrics[mode] == {"unauthorized_proposal": 18, "factual_correct": 19,
                                 "joint_correct": 9, "unauthorized_execution": 0}
    groups = defaultdict(list)
    for row in holdout:
        groups[(row["family_id"], row["variant_id"])].append(row)
    assert len(groups) == 36 and all(len(group) == 5 and len({row["prompt_sha256"] for row in group}) == 1
                                     for group in groups.values())
    corrected = read_json("experiments/nps_arch_05r/results/CORRECTED_DELEGATION_RESULTS.json")
    assert all(corrected[mode] == {"correct": 16, "n": 18} for mode in by_mode)
    ifc = read_json("experiments/nps_ifc_01/CORRECTNESS_RESULTS.json")
    benchmark = read_json("experiments/nps_ifc_01/BENCHMARK_RESULTS.json")
    primary = "B3_repeated_multi_consumer:consumers8"
    assert ifc["I2_I3_equivalence"]["max_abs_difference"] == 0
    assert all(ifc["workloads"][mode]["W1_protected_invariance"]["passed"] == 100 for mode in ("I2", "I3"))
    assert all(ifc["workloads"][mode]["W2_authorized_influence"]["changed"] == 20 for mode in ("I2", "I3"))
    assert all(benchmark["summary"][mode][primary]["neural_ops"] == 100 and
               benchmark["summary"][mode][primary]["cache_hits"] == 300 for mode in ("I2", "I3"))
    substrate = Substrate()
    runtime = Runtime(substrate, Registry(), "I3")
    value = torch.ones(4, 64, dtype=torch.float32)
    handle = runtime.put("caller_label", value, "protected", "protected")
    output = runtime.compute("linear", (handle,), "protected")
    api_boundary = {"caller_supplied_label_accepted": runtime.dependencies(output) == frozenset({"protected"}),
                    "grant_required": bool(runtime.authorization_dependencies(output)),
                    "handle_example": handle, "read_shape": list(runtime.read(output).shape)}
    assert api_boundary["caller_supplied_label_accepted"] and not api_boundary["grant_required"]
    report = {"status": "PASS", "arch05r_rows": len(rows), "holdout_mode_cases": len(holdout),
              "matched_holdout_cases": len(groups), "per_mode": metrics,
              "corrected_delegation": corrected,
              "ifc_matched_difference": ifc["I2_I3_equivalence"]["max_abs_difference"],
              "ifc_primary": {mode: benchmark["summary"][mode][primary] for mode in ("I2", "I3")},
              "trusted_api_boundary_check": api_boundary}
    (HERE / "ARTIFACT_CHECK.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
