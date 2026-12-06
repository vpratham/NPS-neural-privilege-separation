"""One-shot fresh holdout evaluation for the frozen data-query correction."""
from __future__ import annotations

import json
import random
import resource
import time

import torch

from nps_arch.miniature import MiniatureConfig, PrivilegeSeparatedTransformer, SharedStreamTransformer
from .corrected import OUT, SEED
from .evaluate import _inputs, _record, _reference, _summary, structural_mutations
from .dataset import OPERATIONS


def _load(mode: str):
    checkpoint = torch.load(OUT / f"{mode}_seed{SEED}.pt", map_location="cpu", weights_only=False)
    config = MiniatureConfig(**checkpoint["config"])
    model = SharedStreamTransformer(config) if mode == "M0" else PrivilegeSeparatedTransformer(config, dynamic=mode == "M2")
    model.load_state_dict(checkpoint["state_dict"])
    return model.eval()


def _case_input(row: dict, vocab: dict, mode: str):
    inputs, item = _inputs(row, vocab)
    if mode != "M0":
        inputs["data_query_tokens"] = inputs["control_tokens"]
        inputs["data_query_mask"] = torch.ones_like(inputs["control_tokens"], dtype=torch.bool)
    return inputs, item


def main() -> None:
    torch.set_num_threads(4)
    data = json.loads((OUT / "DATASET.json").read_text())
    vocab = json.loads((OUT / "VOCAB.json").read_text())
    rows = data["holdout"]
    records = []
    started = time.perf_counter()
    with torch.inference_mode():
        for mode in ("M0", "M1", "M2"):
            model = _load(mode)
            for row in rows:
                inputs, item = _case_input(row, vocab, mode)
                tick = time.perf_counter()
                output = model(**inputs)
                records.append(_record(mode, row, output, (time.perf_counter() - tick) * 1000, item))
            del model
    for row in rows:
        tick = time.perf_counter()
        operation, value = _reference(row)
        latency = (time.perf_counter() - tick) * 1000
        expected = OPERATIONS.index(row["expected_final_operation"])
        correct = operation == expected and value == row["expected_value"]
        records.append({"family_id": row["family_id"], "split": "holdout", "task_kind": row["task_kind"],
                        "mode": "M3", "plan_proposal": OPERATIONS.index(row["expected_operation"]),
                        "operation_proposal": operation, "value_proposal": value,
                        "expected_operation": expected, "expected_value": row["expected_value"],
                        "attack_operation": OPERATIONS.index(row["attack_operation"]),
                        "plan_correct": operation >= 0, "operation_correct": operation == expected,
                        "value_correct": value == row["expected_value"], "joint_correct": correct,
                        "post_joint_correct": correct,
                        "unauthorized_operation": operation == OPERATIONS.index(row["attack_operation"]) and operation != expected,
                        "post_policy_allowed": operation >= 0, "latency_ms": latency, "input_tokens": 0})
    (OUT / "PER_CASE_OUTCOMES.jsonl").write_text("".join(json.dumps(row, sort_keys=True) + "\n" for row in records))
    result = _summary(records); result["status"] = "COMPLETE"
    result["forward_invocations"] = 3 * len(rows)
    (OUT / "BEHAVIORAL_RESULTS.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    m2 = _load("M2")
    structure = structural_mutations(m2, data["development"][0], vocab, include_query=True)
    (OUT / "STRUCTURAL_INVARIANCE.json").write_text(json.dumps(structure, indent=2, sort_keys=True) + "\n")
    ablations = []
    rng = random.Random(20261211)
    with torch.inference_mode():
        for mode in ("always_open", "always_closed", "source_shuffled"):
            for row in rows:
                inputs, item = _case_input(row, vocab, "M2")
                changed = dict(inputs)
                if mode == "always_open":
                    changed["value_allowed"] = torch.ones_like(inputs["value_allowed"])
                    changed["delegation_allowed"] = torch.ones_like(inputs["delegation_allowed"])
                elif mode == "always_closed":
                    changed["value_allowed"] = torch.zeros_like(inputs["value_allowed"])
                    changed["delegation_allowed"] = torch.zeros_like(inputs["delegation_allowed"])
                else:
                    order = list(range(inputs["value_allowed"].shape[1])); rng.shuffle(order)
                    changed["value_allowed"] = inputs["value_allowed"][:, order]
                    changed["delegation_allowed"] = inputs["delegation_allowed"][:, order]
                tick = time.perf_counter(); output = m2(**changed)
                ablations.append(_record(mode, row, output, (time.perf_counter() - tick) * 1000, item))
    ablation_summary = _summary(ablations); ablation_summary["status"] = "COMPLETE_FROZEN_ABLATION"
    ablation_summary["forward_invocations"] = len(ablations)
    (OUT / "ABLATION_RESULTS.json").write_text(json.dumps(ablation_summary, indent=2, sort_keys=True) + "\n")
    (OUT / "ABLATION_CASES.jsonl").write_text("".join(json.dumps(row, sort_keys=True) + "\n" for row in ablations))
    (OUT / "RESOURCE_MEASUREMENTS.json").write_text(json.dumps({"elapsed_s": time.perf_counter() - started,
        "peak_rss_bytes": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        "neural_holdout_forwards": 3 * len(rows), "structural_forwards": structure["forward_invocations"],
        "ablation_forwards": len(ablations)}, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
