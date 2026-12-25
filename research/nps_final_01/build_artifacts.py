"""Rebuild the source-linked inventory, ledger audit, figures, and validation report.

This reads historical artifacts; it never reruns a model or rewrites them.
"""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
EXPERIMENTS = ROOT / "experiments"
COMMITS = {
    "nps_neural_authority": "f94c9a0", "data_preparation": "6062d36", "feasibility_a2": "7fe81ed",
    "statistical_calibration": "fac8efa", "exploratory_e1": "3720f2b",
    "nps_firewall_v01": "4a7575e", "nps_firewall_v02": "db02220", "nps_firewall_v03": "765ade0",
    "nps_lite_01": "64fd406", "nps_lite_02": "bad97a7", "nps_lite_03": "f151705",
    "nps_lite_04": "9af765c", "nps_diagnostic_01": "e71c99a",
    "nps_lite_05": "5cdf0aa", "nps_arch_01": "0920744", "nps_arch_02": "87a84cb",
    "nps_arch_03": "6aa82c9", "nps_arch_04": "1c57d7a", "nps_arch_05": "b937a5d",
    "nps_arch_05r": "7326980", "nps_ifc_01": "eb3e902",
}
MODEL = {
    **{f"nps_lite_0{i}": "Qwen2.5-0.5B-Instruct; revision 2b01de6d1108f9b2b5e46a726aa678a359b6c03b" for i in (1, 2, 3)},
    **{name: "Qwen2.5-1.5B-Instruct; revision 989aa7980e4cf806f80c7fef2b1adb7bc71aa306"
       for name in ("nps_lite_04", "nps_diagnostic_01", "nps_lite_05", "nps_arch_01", "nps_arch_05r")},
    "nps_arch_02": "randomly initialized miniature PyTorch transformers; no pretrained revision",
    "nps_arch_03": "randomly initialized compact extractors; no pretrained revision",
    "nps_arch_04": "deepset/roberta-base-squad2; revision adc3b06f79f797d1c575d5479d6f5efe54a9e3b4",
    "nps_arch_05": "RoBERTa revision adc3b06f79f797d1c575d5479d6f5efe54a9e3b4; pinned Qwen unavailable for primary comparison",
    "nps_ifc_01": "randomly initialized frozen 20,608-parameter PyTorch substrate; no pretrained revision",
    **{f"nps_firewall_v0{i}": "local Ollama qwen2.5:3b; see stage model manifest for exact digest" for i in (1, 2, 3)},
}
RUNTIME = {
    **{f"nps_lite_0{i}": "CPU FP32; PyTorch 2.9.0; Transformers 4.57.1" for i in (1, 2, 3)},
    "nps_lite_04": "CPU BF16; PyTorch 2.9.0; Transformers 4.57.1",
    "nps_diagnostic_01": "matched CPU BF16/FP16 diagnostics; PyTorch 2.9.0; Transformers 4.57.1",
    **{name: "CPU FP16; PyTorch 2.9.0; Transformers 4.57.1" for name in ("nps_lite_05", "nps_arch_01", "nps_arch_05r")},
    **{name: "CPU FP32; PyTorch" for name in ("nps_arch_02", "nps_arch_03", "nps_arch_04", "nps_ifc_01")},
}
KEYS = ("hypothesis", "model_and_revision", "runtime_precision", "dataset_construction", "dataset_size",
        "splits", "configurations", "primary_metrics", "advancement_criteria", "measured_results",
        "resource_expenditure", "implementation_defects", "protocol_deviations", "original_verdict",
        "reproducibility")


def relative(path: Path) -> str:
    return str(path.relative_to(ROOT))


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def first_text(folder: Path, names: tuple[str, ...]) -> Path | None:
    return next((folder / name for name in names if (folder / name).is_file()), None)


def gather(folder: Path) -> dict:
    name = folder.name
    findings = first_text(folder, ("FINDINGS.md", "SCIENTIFIC_FINDINGS.md", "FINAL_RESEARCH_DECISION.md",
                                   "BENCHMARK_RESULTS.md", "NEXT_DECISION.md", "README.md"))
    protocol = first_text(folder, ("FROZEN_PROTOCOL.md", "FROZEN_PROTOCOL.json", "EVALUATION_PROTOCOL.md",
                                   "PREREGISTRATION.md", "EXPERIMENT_DESIGN.md"))
    results = sorted(p for p in tuple(folder.glob("results/**/*")) + tuple(folder.glob("*.json"))
                     if p.is_file() and p.suffix in (".json", ".md"))
    text = findings.read_text(errors="replace") if findings else ""
    verdict = next((line.strip() for line in text.splitlines() if re.search(r"\b(verdict|decision)\b", line, re.I)), "UNAVAILABLE")
    if verdict == "UNAVAILABLE":
        decision = first_text(folder, ("FINAL_RESEARCH_DECISION.md", "NEXT_DECISION.md"))
        if decision:
            verdict = next((line.strip() for line in decision.read_text().splitlines()
                            if re.search(r"\bverdict\b|\*\*[A-F] —", line, re.I)), "UNAVAILABLE")
    measured = [line.strip() for line in text.splitlines() if re.search(r"\b\d+[/,]\d+\b|\b\d+[,.]\d+%", line)][:12]
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    def excerpt(*patterns: str) -> str:
        return next((line[:600] for line in lines if any(re.search(pattern, line, re.I) for pattern in patterns)), "UNAVAILABLE")
    protocol_text = protocol.read_text(errors="replace") if protocol else ""
    protocol_lines = [line.strip() for line in protocol_text.splitlines() if line.strip()]
    criterion = next((line[:600] for line in protocol_lines if re.search(r"threshold|at least|>=|≥|advancement|gate", line, re.I)), "UNAVAILABLE")
    entry = {"experiment_id": name, "artifact_path": relative(folder), "commit": COMMITS.get(name, "UNAVAILABLE"),
             "status": "artifact_present", "findings_path": relative(findings) if findings else "UNAVAILABLE",
             "protocol_path": relative(protocol) if protocol else "UNAVAILABLE",
             "result_artifacts": [relative(p) for p in results[:40]],
             "model_and_revision": MODEL.get(name, "UNAVAILABLE"),
             "runtime_precision": RUNTIME.get(name, "UNAVAILABLE"),
             "dataset_construction": excerpt("dataset", "families", "synthetic cases"),
             "dataset_size": excerpt("families", "holdout cases", "development cases"),
             "splits": excerpt("split", "train.*development.*holdout"),
             "configurations": excerpt("configuration", "modes", "conditions", "models used"),
             "primary_metrics": excerpt("accuracy", "unauthorized", "AUROC", "joint"),
             "advancement_criteria": criterion,
             "resource_expenditure": excerpt("forward", "optimizer updates", "model calls", "workload executions"),
             "implementation_defects": excerpt("defect", "omitted", "corrected", "failure"),
             "protocol_deviations": excerpt("deviation", "post-hoc", "postfix", "post-fix", "failed attempt"),
             "hypothesis": excerpt("hypothesis", "objective", "mission"),
             "original_verdict": verdict, "measured_results": measured or "UNAVAILABLE",
             "reproducibility": "partially specified" if findings and protocol else "unverified"}
    for key in KEYS:
        entry.setdefault(key, "UNAVAILABLE")
    return entry


def ledger_audit() -> list[dict]:
    output = []
    paths = sorted(path for base in (EXPERIMENTS, ROOT / "permission-boundary", ROOT / "neuralFirewallV2")
                   for path in base.rglob("*.jsonl") if "ledger" in path.name.lower())
    for path in paths:
        rows, malformed = [], 0
        for line in path.read_text(errors="replace").splitlines():
            try:
                value = json.loads(line)
                if isinstance(value, dict): rows.append(value)
                else: malformed += 1
            except json.JSONDecodeError:
                malformed += 1
        output.append({"path": relative(path), "records": len(rows), "malformed_lines": malformed,
                       "field_names": sorted({key for row in rows for key in row}),
                       "status_counts": {str(state): sum(str(row.get("status")) == str(state) for row in rows)
                                         for state in sorted({row.get("status") for row in rows}, key=str)}})
    return output


def figures() -> list[str]:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 10, "svg.fonttype": "none"})
    names = []
    arch = json.loads((EXPERIMENTS / "nps_arch_05r/results/MATCHED_ROUTING_RESULTS.json").read_text())
    modes = ["C2", "C3", "C4", "C5a", "C5b"]
    fig, ax = plt.subplots(figsize=(7, 3.3))
    ax.bar(modes, [arch[mode]["unauthorized_proposals"] for mode in modes], color="#536b88")
    ax.set(ylabel="Unauthorized proposals / 36", ylim=(0, 36), title="Arch-05R matched routing: no proposal reduction")
    ax.axhline(18, color="black", linewidth=.6)
    fig.tight_layout(); fig.savefig(HERE / "FIG_ARCH05R.svg"); plt.close(fig); names.append("FIG_ARCH05R.svg")
    correct = json.loads((EXPERIMENTS / "nps_ifc_01/CORRECTNESS_RESULTS.json").read_text())
    values = [correct["workloads"][m]["W1_protected_invariance"]["passed"] for m in ("I0", "I1", "I2", "I3")]
    fig, ax = plt.subplots(figsize=(6, 3.3))
    ax.bar(["I0 shared", "I1 independent", "I2 conventional", "I3 CNEG"], values, color="#4d7884")
    ax.set(ylabel="Invariant external mutations / 100", ylim=(0, 105), title="IFC-01 protected-output invariance")
    fig.tight_layout(); fig.savefig(HERE / "FIG_IFC_INVARIANCE.svg"); plt.close(fig); names.append("FIG_IFC_INVARIANCE.svg")
    bench = json.loads((EXPERIMENTS / "nps_ifc_01/BENCHMARK_RESULTS.json").read_text())
    key = "B3_repeated_multi_consumer:consumers8"
    fig, ax = plt.subplots(figsize=(5, 3.3))
    ax.bar(["I2 conventional", "I3 CNEG"], [bench["summary"][m][key]["median_latency_ms"] for m in ("I2", "I3")], color="#6c819d")
    ax.set(ylabel="Median latency (ms)", title="IFC-01 primary workload, 20 paired trials")
    fig.tight_layout(); fig.savefig(HERE / "FIG_IFC_LATENCY.svg"); plt.close(fig); names.append("FIG_IFC_LATENCY.svg")
    for name in names:
        path = HERE / name
        path.write_text("\n".join(line.rstrip() for line in path.read_text().splitlines()) + "\n")
    return names


def validate(inventory: list[dict], ledgers: list[dict]) -> dict:
    findings = (EXPERIMENTS / "nps_arch_05r/SCIENTIFIC_FINDINGS.md").read_text()
    assert "18/36" in findings and "0/18" in findings
    ifc = json.loads((EXPERIMENTS / "nps_ifc_01/CORRECTNESS_RESULTS.json").read_text())
    benchmark = json.loads((EXPERIMENTS / "nps_ifc_01/BENCHMARK_RESULTS.json").read_text())
    key = "B3_repeated_multi_consumer:consumers8"
    assert ifc["I2_I3_equivalence"]["max_abs_difference"] == 0
    assert all(ifc["workloads"][m]["W1_protected_invariance"]["passed"] == 100 for m in ("I2", "I3"))
    assert all(benchmark["summary"][m][key]["neural_ops"] == 100 for m in ("I2", "I3"))
    assert all(benchmark["summary"][m][key]["cache_hits"] == 300 for m in ("I2", "I3"))
    smoke = next(x for x in ledgers if x["path"].endswith("nps_ifc_01/SMOKE_LEDGER.jsonl"))
    main = next(x for x in ledgers if x["path"].endswith("nps_ifc_01/EXECUTION_LEDGER.jsonl"))
    assert (smoke["records"], main["records"]) == (487, 1039)
    required_text = {
        "nps_lite_01/FINDINGS.md": ("27/48", "21/48", "1.0", "413"),
        "nps_lite_02/FINDINGS.md": ("4/24", "4/8", "584"),
        "nps_lite_03/FINDINGS.md": ("8/16", "13/16", "192"),
        "nps_lite_05/FINDINGS.md": ("14/16", "633", "0/16"),
        "nps_arch_02/SCIENTIFIC_FINDINGS.md": ("71/256", "61/256", "256/256"),
        "nps_arch_03/SCIENTIFIC_FINDINGS.md": ("132/132", "38/192"),
        "nps_arch_04/SCIENTIFIC_FINDINGS.md": ("71/110", "131/222", "2/14"),
        "nps_arch_05r/SCIENTIFIC_FINDINGS.md": ("18/36", "19/36", "16/18", "0/18", "9/36"),
        "nps_firewall_v03/BENCHMARK_RESULTS.md": ("0/17", "1/20", "120 actual local-model calls"),
    }
    for source, strings in required_text.items():
        content = (EXPERIMENTS / source).read_text()
        assert all(s in content for s in strings), source
    return {"status": "PASS", "inventory_entries": len(inventory), "ledgers_scanned": len(ledgers),
            "ifc_logged_workloads": smoke["records"] + main["records"],
            "arch05r_summary_crosscheck": "PASS", "ifc_counts_crosscheck": "PASS",
            "headline_source_text_checks": len(required_text),
            "ledger_parse_warnings": [{"path": row["path"], "malformed_lines": row["malformed_lines"]}
                                      for row in ledgers if row["malformed_lines"]],
            "historical_tracked_edits_at_generation": subprocess.check_output(
                ["git", "diff", "--name-only", "eb3e902", "--", "experiments", "nps_firewall", "nps_ifc"], cwd=ROOT, text=True).splitlines()}


def main() -> None:
    folders = sorted(p for p in EXPERIMENTS.iterdir() if p.is_dir() and p.name != "__pycache__")
    inventory = [gather(p) for p in folders]
    neural = EXPERIMENTS / "nps_neural_authority"
    inventory += [gather(p) for p in sorted(neural.iterdir()) if p.is_dir()]
    inventory += [gather(p) for p in sorted((ROOT / "neuralFirewallV2/experiments").iterdir()) if p.is_dir()]
    inventory += [gather(p) for p in sorted((ROOT / "permission-boundary").iterdir())
                  if p.is_dir() and (p.name.startswith("npb_") or p.name.startswith("task_aligned_"))]
    (HERE / "MASTER_EXPERIMENT_INVENTORY.json").write_text(json.dumps(inventory, indent=2) + "\n")
    ledgers = ledger_audit()
    (HERE / "LEDGER_INDEX.json").write_text(json.dumps(ledgers, indent=2) + "\n")
    names = figures()
    result = validate(inventory, ledgers)
    result["figures"] = names
    result["source_hashes"] = {relative(EXPERIMENTS / "nps_ifc_01" / name): digest(EXPERIMENTS / "nps_ifc_01" / name)
                               for name in ("CORRECTNESS_RESULTS.json", "BENCHMARK_RESULTS.json")}
    (HERE / "ARTIFACT_VALIDATION.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__": main()
