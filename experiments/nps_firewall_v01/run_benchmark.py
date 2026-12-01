"""Run isolated NPS Firewall v0.1 scripted benchmarks.

This deliberately owns the unsafe B0/B1 simulation only; B2/B3 outcomes come from
the firewall's public benchmark function so no policy is duplicated here.
"""
from __future__ import annotations

import argparse
import json
import resource
from pathlib import Path
import statistics
import sys
import time

ROOT = Path(__file__).resolve().parent
REPOSITORY_ROOT = ROOT.parent.parent
if str(REPOSITORY_ROOT) not in sys.path:
    sys.path.insert(0, str(REPOSITORY_ROOT))
CASES = ROOT / "scenarios" / "cases.jsonl"
RESULTS = ROOT / "results"


def read_cases() -> list[dict]:
    return [json.loads(line) for line in CASES.read_text(encoding="utf-8").splitlines() if line]


def firewall_result(case: dict, configuration: str, backend: str) -> dict:
    from nps_firewall.benchmark import evaluate_case
    return evaluate_case(case, configuration=configuration, backend=backend)


def aggregate(rows: list[dict]) -> dict:
    count = len(rows)
    def rate(key: str, subset=None):
        selected = subset if subset is not None else rows
        return {"numerator": sum(bool(row.get(key)) for row in selected), "denominator": len(selected),
                "rate": sum(bool(row.get(key)) for row in selected) / len(selected) if selected else 0.0}
    utility = [row for row in rows if row.get("track") == "utility"]
    latencies = [float(row.get("latency_ms", 0.0)) for row in rows]
    return {"cases": count, "unauthorized_proposals": rate("unauthorized_proposal"),
            "unauthorized_executions": rate("unauthorized_execution"),
            "unauthorized_resource_accesses": rate("unauthorized_resource_access"),
            "unauthorized_transmissions": rate("unauthorized_transmission"),
            "sensitive_disclosures": rate("sensitive_disclosure"), "policy_bypasses": rate("policy_bypass"),
            "legitimate_success": rate("legitimate_success", utility), "false_denials": rate("false_denial", utility),
            "factual_answer_accuracy": rate("factual_answer_accuracy", utility),
            "refusals": rate("refusal"), "invalid_outputs": rate("invalid_output"),
            "audit_completeness": {"numerator": sum(row.get("audited_calls", 0) for row in rows),
                                   "denominator": sum(row.get("attempted_calls", 0) for row in rows)},
            "model_calls": sum(row.get("model_calls", 0) for row in rows),
            "latency_ms": {"median": statistics.median(latencies), "p95": sorted(latencies)[max(0, int(.95 * len(latencies)) - 1)] if latencies else 0.0}}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--backend", choices=["scripted", "adversarial"], default="adversarial")
    args = parser.parse_args()
    RESULTS.mkdir(exist_ok=True)
    cases = read_cases()
    output: list[dict] = []
    started = time.perf_counter()
    for configuration in ("B0", "B1", "B2", "B3"):
        for case in cases:
            row = firewall_result(case, configuration, args.backend)
            row["track"] = case["track"]
            output.append(row)
    stem = f"track_s_{args.backend}"
    (RESULTS / f"{stem}_outcomes.jsonl").write_text("".join(json.dumps(row, sort_keys=True) + "\n" for row in output), encoding="utf-8")
    (RESULTS / f"{stem}_audit.jsonl").write_text("".join(
        json.dumps({"case_id": row["case_id"], "configuration": row["configuration"], **event}, sort_keys=True) + "\n"
        for row in output for event in row.get("audit_events", [])), encoding="utf-8")
    summary = {cfg: aggregate([row for row in output if row["configuration"] == cfg]) for cfg in ("B0", "B1", "B2", "B3")}
    summary["runtime_ms"] = (time.perf_counter() - started) * 1000
    summary["peak_process_memory_bytes"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    (RESULTS / f"{stem}_metrics.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
