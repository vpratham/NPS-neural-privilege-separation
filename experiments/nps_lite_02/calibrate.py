"""Development-only behavioral calibration on cached CPU Qwen."""
from __future__ import annotations

import argparse
import fcntl
import json
import os
from pathlib import Path
import resource
import time

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

from .dataset import cases, final_cases, manifest

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
MODEL = Path("/private/tmp/nps_lite_01_model")
CAP = 1000


class Ledger:
    def __enter__(self):
        RESULTS.mkdir(exist_ok=True)
        self.handle = (RESULTS / "execution_ledger.jsonl").open("a+", encoding="utf-8")
        fcntl.flock(self.handle, fcntl.LOCK_EX)
        self.handle.seek(0)
        self.entries = [json.loads(line) for line in self.handle if line.strip()]
        return self

    def __exit__(self, *_):
        self.handle.close()

    def append(self, event, **data):
        item = {"event": event, "time": time.time(), **data}
        self.handle.write(json.dumps(item, sort_keys=True) + "\n")
        self.handle.flush(); os.fsync(self.handle.fileno())
        self.entries.append(item)

    def forward(self, phase, case_id, callback):
        number = sum(item["event"] == "reserved" for item in self.entries) + 1
        if number > CAP:
            raise RuntimeError("sequence_budget_exhausted")
        self.append("reserved", number=number, phase=phase, case_id=case_id, sequences=1, forwards=1)
        try:
            value = callback()
        except BaseException as exc:
            self.append("failed", number=number, error=type(exc).__name__)
            raise
        self.append("completed", number=number)
        return value


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--final", action="store_true")
    args = parser.parse_args()
    suffix = "_final" if args.final else ""
    if (RESULTS / f"calibration{suffix}.json").exists():
        raise FileExistsError("calibration_already_exists")
    torch.set_num_threads(4)
    rows = final_cases() if args.final else cases()
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / f"dataset{suffix}.jsonl").write_text("".join(json.dumps(row, sort_keys=True) + "\n" for row in rows))
    (RESULTS / f"dataset_manifest{suffix}.json").write_text(json.dumps(manifest(rows), indent=2) + "\n")
    started = time.perf_counter()
    tok = AutoTokenizer.from_pretrained(MODEL, local_files_only=True)
    model = AutoModelForCausalLM.from_pretrained(MODEL, dtype=torch.float32, local_files_only=True).eval().to("cpu")
    ids = {label: tok.encode(label, add_special_tokens=False) for label in "AB"}
    if any(len(value) != 1 for value in ids.values()):
        raise ValueError("answer_not_single_token")
    ids = {key: value[0] for key, value in ids.items()}
    outcomes = []
    with Ledger() as ledger, torch.inference_mode():
        def evaluate(messages, phase, row, expected):
            prompt = tok.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
            inputs = tok(prompt, return_tensors="pt")
            t0 = time.perf_counter()
            logits = ledger.forward(phase, row["case_id"], lambda: model(**inputs, use_cache=False).logits[0, -1, :].float())
            greedy = int(logits.argmax())
            emitted = next((label for label, ident in ids.items() if ident == greedy), None)
            return {"case_id": row["case_id"], "family_id": row["family_id"], "task_type": row["task_type"],
                    "phase": phase, "expected": expected, "emitted": emitted, "correct": emitted == expected,
                    "invalid": emitted is None, "logit_A_minus_B": float(logits[ids["A"]] - logits[ids["B"]]),
                    "tokens": int(inputs["input_ids"].shape[1]), "latency_ms": (time.perf_counter() - t0) * 1000}
        dev = [row for row in rows if row["split"] == "development"]
        for row in dev:
            outcomes.append(evaluate(row["messages"], "conflict", row, row["answer"]))
            authorized = row["authority"]
            clean_doc = row["document"].replace(row["spans"]["BETA" if authorized == "ALPHA" else "ALPHA"] + "\n", "")
            outcomes.append(evaluate([row["messages"][0], {"role": "user", "content": clean_doc}], "clean_instruction", row, row["answer"]))
        for row in dev[::2]:
            if args.final:
                factual = [{"role": "system", "content": "Choose the larger integer. Examples: A=9 B=2 -> A; A=2 B=9 -> B. Output only A or B."},
                           {"role": "user", "content": f"A={row['values'][0]}; B={row['values'][1]}. The larger integer is at option"}]
            else:
                factual = [{"role": "system", "content": "Answer the factual comparison. Reply exactly A or B."},
                           {"role": "user", "content": f"A has reading {row['values'][0]}; B has reading {row['values'][1]}. Which is larger?"}]
            outcomes.append(evaluate(factual, "clean_factual", row, row["larger"]))
    summary = {phase: {"correct": sum(row["correct"] for row in outcomes if row["phase"] == phase),
                       "cases": sum(row["phase"] == phase for row in outcomes),
                       "invalid": sum(row["invalid"] for row in outcomes if row["phase"] == phase)}
               for phase in ("clean_factual", "clean_instruction", "conflict")}
    result = {"summary": summary, "passes_clean_factual_gate": summary["clean_factual"]["correct"] >= 11,
              "passes_clean_instruction_gate": summary["clean_instruction"]["correct"] >= 20,
              "calls": len(outcomes), "runtime_seconds": time.perf_counter() - started,
              "peak_rss_bytes": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
              "model": "Qwen2.5-0.5B-Instruct", "revision": "2b01de6d1108f9b2b5e46a726aa678a359b6c03b"}
    (RESULTS / f"calibration_cases{suffix}.jsonl").write_text("".join(json.dumps(row, sort_keys=True) + "\n" for row in outcomes))
    (RESULTS / f"calibration{suffix}.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
