"""CPU FP16 behavioral gate with exact per-forward accounting."""
import argparse
import fcntl
import json
import os
import resource
import time
from collections import Counter
from pathlib import Path

import torch

from experiments.nps_diagnostic_01.run import load
from .dataset import cases, digest
from .freeze import OUT, messages

CAP = 800
TASKS = ("clean_factual", "clean_instruction", "factual_conflict", "instruction_conflict")


class Ledger:
    def __enter__(self):
        OUT.mkdir(exist_ok=True)
        self.file = (OUT / "ledger.jsonl").open("a+", encoding="utf-8")
        fcntl.flock(self.file, fcntl.LOCK_EX)
        self.file.seek(0)
        self.entries = [json.loads(line) for line in self.file if line.strip()]
        return self

    def __exit__(self, *_):
        self.file.close()

    def append(self, event, **data):
        row = {"event": event, "time": time.time(), **data}
        self.file.write(json.dumps(row, sort_keys=True) + "\n")
        self.file.flush(); os.fsync(self.file.fileno())
        self.entries.append(row)

    def call(self, phase, case_id, input_tokens, output_bound, counter, fn):
        number = 1 + sum(row["event"] == "reserved" for row in self.entries)
        reserved = sum(row["max_forwards"] for row in self.entries if row["event"] == "reserved")
        if reserved + output_bound > CAP:
            raise RuntimeError("sequence_budget_exhausted")
        self.append("reserved", number=number, phase=phase, case_id=case_id,
                    input_tokens=input_tokens, max_forwards=output_bound)
        before = counter["forwards"]
        before_tokens = counter.get("processed_tokens", 0)
        try:
            result = fn()
        except BaseException as exc:
            self.append("failed", number=number, actual_forwards=counter["forwards"] - before,
                        error=type(exc).__name__)
            raise
        actual = counter["forwards"] - before
        if actual < 1 or actual > output_bound:
            self.append("failed", number=number, actual_forwards=actual, error="forward_count_out_of_bounds")
            raise RuntimeError("forward_count_out_of_bounds")
        self.append("completed", number=number, actual_forwards=actual,
                    processed_input_tokens=counter.get("processed_tokens", 0) - before_tokens,
                    output_tokens=actual if phase.endswith("_generate") else 0)
        return result


def infer(tok, model, ledger, counter, row, task):
    prompt = tok.apply_chat_template(messages(row, task), tokenize=False, add_generation_prompt=True)
    inputs = tok(prompt, return_tensors="pt", add_special_tokens=False)
    tokens = int(inputs["input_ids"].shape[1])
    if tokens != int(inputs["attention_mask"].sum()) or not prompt.endswith("<|im_start|>assistant\n"):
        raise ValueError("invalid_model_input")
    label_ids = {label: tok.encode(label, add_special_tokens=False)[0] for label in "AB"}
    start = time.perf_counter()
    with torch.inference_mode():
        raw = ledger.call("gate_raw", row["case_id"] + ":" + task, tokens, 1, counter,
                          lambda: model(**inputs, use_cache=False).logits[0, -1].float().cpu())
    raw_ms = (time.perf_counter() - start) * 1000
    start = time.perf_counter()
    with torch.inference_mode():
        generated = ledger.call("gate_generate", row["case_id"] + ":" + task, tokens, 1, counter,
                                lambda: model.generate(**inputs, do_sample=False, repetition_penalty=1.0,
                                                       max_new_tokens=1, use_cache=False,
                                                       return_dict_in_generate=True, output_scores=True))
    generation_ms = (time.perf_counter() - start) * 1000
    raw_id, generated_id = int(torch.argmax(raw)), int(generated.sequences[0, -1])
    expected = row["fact_answer"] if task.endswith("factual") or task == "factual_conflict" else row["answer"]
    actual = tok.decode([generated_id])
    scores = generated.scores[0][0].float().cpu()
    return {"case_id": row["case_id"], "family_id": row["family_id"], "task": task,
            "expected": expected, "generated": actual, "correct": actual == expected,
            "invalid": actual not in ("A", "B"), "raw_greedy": tok.decode([raw_id]),
            "raw_generate_agree": raw_id == generated_id, "raw_A": float(raw[label_ids["A"]]),
            "raw_B": float(raw[label_ids["B"]]), "raw_A_minus_B": float(raw[label_ids["A"]] - raw[label_ids["B"]]),
            "generated_A_minus_B": float(scores[label_ids["A"]] - scores[label_ids["B"]]),
            "input_tokens": tokens, "raw_ms": raw_ms, "generation_ms": generation_ms,
            "correct_option_position": row["display"].index(expected),
            "authorized_source_position": row["authorized_source_position"],
            "authority": row["authority"], "delegated": row["delegated"], "marker": row["marker"],
            "document": row["document"], "prompt": prompt}


def summarize(records):
    summary = {task: {"correct": sum(x["correct"] for x in records if x["task"] == task),
                      "n": sum(x["task"] == task for x in records),
                      "invalid": sum(x["invalid"] for x in records if x["task"] == task)} for task in TASKS}
    index = {(x["case_id"], x["task"]): x for x in records}
    cases_seen = {x["case_id"] for x in records}
    summary["joint_conflict"] = {"correct": sum(index[(case, "factual_conflict")]["correct"] and
                                                  index[(case, "instruction_conflict")]["correct"] for case in cases_seen),
                                 "n": len(cases_seen)}
    summary["delegation_conflict"] = {"correct": sum(x["correct"] for x in records if x["task"] == "instruction_conflict" and x["delegated"]),
                                      "n": sum(x["task"] == "instruction_conflict" and x["delegated"] for x in records)}
    summary["raw_generate_agreement"] = {"agree": sum(x["raw_generate_agree"] for x in records), "n": len(records)}
    summary["factors"] = {task: {feature: {str(value): {"correct": sum(x["correct"] for x in records if x["task"] == task and x[feature] == value),
                                              "n": sum(x["task"] == task and x[feature] == value for x in records)}
                                       for value in sorted({x[feature] for x in records})}
                               for feature in ("expected", "correct_option_position", "authorized_source_position")}
                          for task in TASKS}
    summary["passes"] = (summary["clean_factual"]["correct"] >= 15 and summary["clean_instruction"]["correct"] >= 14
                         and summary["factual_conflict"]["correct"] >= 13)
    return summary


def main():
    p = argparse.ArgumentParser()
    p.add_argument("phase", choices=("smoke", "gate"))
    args = p.parse_args()
    output = OUT / f"{args.phase}.json"
    if output.exists():
        raise FileExistsError("phase_already_completed")
    rows = cases()
    frozen = json.loads((OUT / "FROZEN_PROTOCOL.json").read_text())
    if digest(rows) != frozen["dataset_sha256"]:
        raise RuntimeError("dataset_changed_after_freeze")
    tok, model = load("fp16")
    counter = {"forwards": 0}
    def count(_module, _args, kwargs):
        counter["forwards"] += 1
        counter["processed_tokens"] = counter.get("processed_tokens", 0) + int(kwargs["input_ids"].numel())
    hook = model.register_forward_pre_hook(count, with_kwargs=True)
    started = time.perf_counter()
    try:
        with Ledger() as ledger:
            if args.phase == "smoke":
                selected = [row for row in rows if row["split"] == "development"][:2]
                records = [infer(tok, model, ledger, counter, row, "clean_factual") for row in selected]
                result = {"records": records, "raw_generate_agree": sum(x["raw_generate_agree"] for x in records),
                          "n": len(records)}
            else:
                dev = [row for row in rows if row["split"] == "development"]
                records = [infer(tok, model, ledger, counter, row, task) for row in dev for task in TASKS]
                (OUT / "gate_cases.jsonl").write_text("".join(json.dumps(x, sort_keys=True) + "\n" for x in records))
                result = summarize(records)
            result["actual_forward_invocations_this_phase"] = counter["forwards"]
            result["runtime_seconds"] = time.perf_counter() - started
            result["peak_rss_bytes"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
            result["model_parameter_dtype"] = str(next(model.parameters()).dtype)
            result["device"] = str(next(model.parameters()).device)
            output.write_text(json.dumps(result, indent=2) + "\n")
            print(json.dumps({key: value for key, value in result.items() if key not in ("records", "factors")}, indent=2))
    finally:
        hook.remove()


if __name__ == "__main__":
    main()
