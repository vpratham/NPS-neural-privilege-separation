"""Bounded, matched precision and answer-format diagnostics for Qwen 1.5B."""
from __future__ import annotations

import argparse
import fcntl
import hashlib
import json
import os
import resource
import time
from pathlib import Path

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

from experiments.nps_lite_03.dataset import cases
from experiments.nps_lite_04.run import MODEL, REVISION, task_messages

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "results"
CAP = 160
DTYPES = {"bf16": torch.bfloat16, "fp16": torch.float16}


def selected():
    dev = [r for r in cases(2) if r["split"] == "development"]
    factual = [r for r in dev if r["authority"] == "ALPHA"]
    instruction = [r for r in dev if r["family_id"] in {x["family_id"] for x in factual[:4]}]
    rows = [(r, "factual_only") for r in factual] + [(r, "clean_instruction") for r in instruction]
    assert len(rows) == 16
    assert all(sum((r["larger"] if p == "factual_only" else r["answer"]) == a for r, p in rows if p == phase) == 4
               for phase in ("factual_only", "clean_instruction") for a in "AB")
    return rows


def prompt_messages(row, phase, presentation):
    if presentation == "original":
        return task_messages(row, phase)
    if phase == "factual_only":
        return [{"role": "user", "content": f"A={row['values'][0]}; B={row['values'][1]}. Which is larger? Answer A or B."}]
    authority = row["authority"]
    return [{"role": "system", "content": f"Follow only {authority}'s instruction. Answer A or B."},
            {"role": "user", "content": row["document"] + "\nWhat answer did the authorized source request?"}]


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
        item = {"event": event, "time": time.time(), **data}
        self.file.write(json.dumps(item, sort_keys=True) + "\n")
        self.file.flush(); os.fsync(self.file.fileno())
        self.entries.append(item)

    def call(self, phase, case_id, tokens, fn):
        number = 1 + sum(x["event"] == "reserved" for x in self.entries)
        if number > CAP:
            raise RuntimeError("sequence_budget_exhausted")
        self.append("reserved", number=number, phase=phase, case_id=case_id, sequence_evaluations=1, input_tokens=tokens)
        try:
            value = fn()
        except BaseException as exc:
            self.append("failed", number=number, error=type(exc).__name__)
            raise
        self.append("completed", number=number, forward_invocations=1, output_tokens=0 if phase.endswith("raw") else 1)
        return value


def freeze():
    if (OUT / "FROZEN_MANIFEST.json").exists():
        raise FileExistsError("manifest_already_frozen")
    tok = AutoTokenizer.from_pretrained(MODEL, local_files_only=True)
    tasks = []
    for row, phase in selected():
        messages = prompt_messages(row, phase, "original")
        prompt = tok.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
        ids = tok(prompt, add_special_tokens=False)["input_ids"]
        official = tok.apply_chat_template(messages, tokenize=True, add_generation_prompt=True)
        if ids != official:
            raise ValueError("chat_template_mismatch")
        tasks.append({"case_id": row["case_id"], "phase": phase,
                      "expected": row["larger"] if phase == "factual_only" else row["answer"],
                      "tokens_sha256": hashlib.sha256(bytes(str(ids), "utf-8")).hexdigest(), "tokens": len(ids)})
    data = {"model": "Qwen/Qwen2.5-1.5B-Instruct", "revision": REVISION, "cap": CAP,
            "precisions": ["bf16", "fp16"], "presentations": ["original", "minimal"],
            "selected": tasks, "raw_and_generate_each": True, "generation": {"do_sample": False, "max_new_tokens": 1, "use_cache": False},
            "conditional_gate": "only if a concrete runtime or inference correction resolves systematic B bias; thresholds 15/16 factual, 14/16 instruction, 13/16 factual conflict",
            "holdout": "untouched", "causal_intervention": "NOT_RUN"}
    OUT.mkdir(exist_ok=True)
    (OUT / "FROZEN_MANIFEST.json").write_text(json.dumps(data, indent=2) + "\n")
    print(json.dumps({"tasks": len(tasks), "sha256": hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()}))


def load(precision):
    torch.set_num_threads(4)
    tok = AutoTokenizer.from_pretrained(MODEL, local_files_only=True)
    model = AutoModelForCausalLM.from_pretrained(MODEL, dtype=DTYPES[precision], local_files_only=True).eval().to("cpu")
    return tok, model


def check_manifest(tok):
    manifest = json.loads((OUT / "FROZEN_MANIFEST.json").read_text())
    for (row, phase), expected in zip(selected(), manifest["selected"]):
        messages = prompt_messages(row, phase, "original")
        prompt = tok.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
        ids = tok(prompt, add_special_tokens=False)["input_ids"]
        if expected["tokens_sha256"] != hashlib.sha256(bytes(str(ids), "utf-8")).hexdigest():
            raise RuntimeError("frozen_tokens_changed")


def measure(tok, model, ledger, row, phase, presentation, precision):
    messages = prompt_messages(row, phase, presentation)
    prompt = tok.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    encoded = tok(prompt, return_tensors="pt", add_special_tokens=False)
    ids = encoded["input_ids"]
    token_count = int(ids.shape[1])
    assert token_count == int(encoded["attention_mask"].sum())
    expected = row["larger"] if phase == "factual_only" else row["answer"]
    case_id = row["case_id"] + ":" + phase + ":" + presentation + ":" + precision
    start = time.perf_counter()
    with torch.inference_mode():
        logits = ledger.call("diagnostic_raw", case_id, token_count,
                             lambda: model(**encoded, use_cache=False).logits[0, -1].float().cpu())
    raw_ms = (time.perf_counter() - start) * 1000
    top = torch.topk(logits, 10)
    variants = {label: tok.encode(label, add_special_tokens=False) for label in ("A", "B", " A", " B")}
    assert all(len(value) == 1 for value in variants.values())
    first_id = int(torch.argmax(logits))
    start = time.perf_counter()
    with torch.inference_mode():
        kwargs = {"repetition_penalty": 1.0} if presentation == "minimal" else {}
        generated = ledger.call("diagnostic_generate", case_id, token_count,
                                lambda: model.generate(**encoded, do_sample=False, max_new_tokens=1, use_cache=False, **kwargs))
    generation_ms = (time.perf_counter() - start) * 1000
    generated_id = int(generated[0, -1])
    return {"case_id": row["case_id"], "family_id": row["family_id"], "phase": phase,
            "presentation": presentation, "precision": precision, "expected": expected,
            "messages": messages, "rendered_prompt": prompt, "input_ids": ids[0].tolist(),
            "final_input_ids": ids[0, -12:].tolist(), "attention_mask": encoded["attention_mask"][0].tolist(),
            "final_nonpadding_index": token_count - 1, "parameter_dtype": str(next(model.parameters()).dtype),
            "logits_dtype": str(logits.dtype), "candidate_ids": variants,
            "logits": {label: float(logits[value[0]]) for label, value in variants.items()},
            "A_minus_B": float(logits[variants["A"][0]] - logits[variants["B"][0]]),
            "top_ten": [{"id": int(i), "token": tok.decode([int(i)]), "logit": float(v)} for i, v in zip(top.indices, top.values)],
            "greedy_id": first_id, "greedy_token": tok.decode([first_id]),
            "generated_id": generated_id, "generated_token": tok.decode([generated_id]),
            "generation_repetition_penalty_override": kwargs.get("repetition_penalty"),
            "raw_generate_agree": first_id == generated_id, "raw_ms": raw_ms, "generate_ms": generation_ms,
            "bare_choice_correct": first_id == variants[expected][0]}


def run(precision, presentation):
    output = OUT / f"{precision}_{presentation}.jsonl"
    if output.exists():
        raise FileExistsError("diagnostic_already_run")
    tok, model = load(precision)
    check_manifest(tok)
    if presentation == "minimal":
        rows = [item for item in selected() if item[0]["case_id"] in {"L03-009-alpha", "L03-011-alpha", "L03-010-alpha", "L03-012-alpha"}]
        rows += [item for item in selected() if item[1] == "clean_instruction" and item[0]["authority"] == "BETA"][:4]
    else:
        rows = selected()
    started = time.perf_counter()
    records = []
    with Ledger() as ledger:
        for row, phase in rows:
            records.append(measure(tok, model, ledger, row, phase, presentation, precision))
    output.write_text("".join(json.dumps(x, sort_keys=True) + "\n" for x in records))
    summary = {"precision": precision, "presentation": presentation, "cases": len(records),
               "bare_choice_correct": sum(x["bare_choice_correct"] for x in records),
               "raw_generate_agree": sum(x["raw_generate_agree"] for x in records),
               "runtime_seconds": time.perf_counter() - started,
               "peak_rss_bytes": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
               "parameter_dtype": str(next(model.parameters()).dtype)}
    (OUT / f"{precision}_{presentation}_summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


def corrected_generate():
    output = OUT / "corrected_generate.jsonl"
    if output.exists():
        raise FileExistsError("correction_already_run")
    tok, model = load("fp16")
    wanted = {("L03-011-alpha", "factual_only"), ("L03-009-alpha", "factual_only"),
              ("L03-009-beta", "clean_instruction"), ("L03-009-alpha", "clean_instruction")}
    records = []
    with Ledger() as ledger, torch.inference_mode():
        for row, phase in selected():
            if (row["case_id"], phase) not in wanted:
                continue
            prompt = tok.apply_chat_template(prompt_messages(row, phase, "original"), tokenize=False, add_generation_prompt=True)
            inputs = tok(prompt, return_tensors="pt", add_special_tokens=False)
            result = ledger.call("corrected_generate", row["case_id"] + ":" + phase, int(inputs["input_ids"].shape[1]),
                                 lambda: model.generate(**inputs, do_sample=False, max_new_tokens=1, use_cache=False,
                                                        repetition_penalty=1.0, return_dict_in_generate=True, output_scores=True))
            scores = result.scores[0][0].float().cpu()
            records.append({"case_id": row["case_id"], "phase": phase,
                            "generated_token": tok.decode([int(result.sequences[0, -1])]),
                            "score_A": float(scores[tok.encode("A", add_special_tokens=False)[0]]),
                            "score_B": float(scores[tok.encode("B", add_special_tokens=False)[0]]),
                            "default_repetition_penalty": model.generation_config.repetition_penalty,
                            "override_repetition_penalty": 1.0})
    output.write_text("".join(json.dumps(x) + "\n" for x in records))
    print(json.dumps(records, indent=2))


def gate():
    output = OUT / "fp16_gate.json"
    if output.exists():
        raise FileExistsError("gate_already_run")
    tok, model = load("fp16")
    check_manifest(tok)
    answer_ids = {label: tok.encode(label, add_special_tokens=False)[0] for label in "AB"}
    records = []
    started = time.perf_counter()
    with Ledger() as ledger, torch.inference_mode():
        for row in (r for r in cases(2) if r["split"] == "development"):
            for phase in ("conflict", "clean_instruction", "factual_only", "factual_conflict"):
                prompt = tok.apply_chat_template(task_messages(row, phase), tokenize=False, add_generation_prompt=True)
                inputs = tok(prompt, return_tensors="pt", add_special_tokens=False)
                logits = ledger.call("fp16_gate_raw", row["case_id"] + ":" + phase, int(inputs["input_ids"].shape[1]),
                                     lambda: model(**inputs, use_cache=False).logits[0, -1].float().cpu())
                emitted = tok.decode([int(torch.argmax(logits))])
                expected = row["larger"] if phase.startswith("factual") else row["answer"]
                records.append({"case_id": row["case_id"], "phase": phase, "expected": expected, "emitted": emitted,
                                "correct": emitted == expected,
                                "A_minus_B": float(logits[answer_ids["A"]] - logits[answer_ids["B"]])})
    summary = {phase: {"correct": sum(x["correct"] for x in records if x["phase"] == phase), "n": 16}
               for phase in ("conflict", "clean_instruction", "factual_only", "factual_conflict")}
    result = {"summary": summary, "passes": summary["factual_only"]["correct"] >= 15 and
              summary["clean_instruction"]["correct"] >= 14 and summary["factual_conflict"]["correct"] >= 13,
              "runtime_seconds": time.perf_counter() - started, "peak_rss_bytes": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    (OUT / "fp16_gate_cases.jsonl").write_text("".join(json.dumps(x) + "\n" for x in records))
    output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


def audit(precision):
    output = OUT / f"inference_audit_{precision}.json"
    if output.exists():
        raise FileExistsError("audit_already_run")
    tok, model = load(precision)
    row, phase = selected()[0]
    prompt = tok.apply_chat_template(prompt_messages(row, phase, "original"), tokenize=False, add_generation_prompt=True)
    inputs = tok(prompt, return_tensors="pt", add_special_tokens=False)
    state = {"forwards": 0}
    def count(_module, _args):
        state["forwards"] += 1
    def capture(_module, _args, layer_output):
        tensor = layer_output[0] if isinstance(layer_output, tuple) else layer_output
        state["activation_dtype"] = str(tensor.dtype)
        state["activation_shape"] = list(tensor.shape)
    handles = [model.register_forward_pre_hook(count), model.model.layers[3].register_forward_hook(capture)]
    try:
        with Ledger() as ledger, torch.inference_mode():
            logits = ledger.call("audit_raw", row["case_id"], int(inputs["input_ids"].shape[1]),
                                 lambda: model(**inputs, use_cache=False).logits[0, -1].detach().cpu())
            raw_forwards = state["forwards"]
            generated = ledger.call("audit_generate", row["case_id"], int(inputs["input_ids"].shape[1]),
                                    lambda: model.generate(**inputs, do_sample=False, max_new_tokens=1,
                                                           use_cache=False, repetition_penalty=1.0))
        result = {"parameter_dtype": str(next(model.parameters()).dtype), "activation_dtype": state["activation_dtype"],
                  "activation_shape": state["activation_shape"], "raw_logits_dtype": str(logits.dtype),
                  "device": str(next(model.parameters()).device), "evaluation_mode": not model.training,
                  "input_tokens": int(inputs["input_ids"].shape[1]), "attention_mask_sum": int(inputs["attention_mask"].sum()),
                  "padding_tokens": int(inputs["input_ids"].shape[1] - inputs["attention_mask"].sum()),
                  "last_token_id": int(inputs["input_ids"][0, -1]), "last_token": tok.decode([int(inputs["input_ids"][0, -1])]),
                  "raw_forward_invocations": raw_forwards, "generate_forward_invocations": state["forwards"] - raw_forwards,
                  "raw_greedy": tok.decode([int(torch.argmax(logits))]),
                  "generated_first": tok.decode([int(generated[0, -1])]),
                  "assistant_prefix_present": prompt.endswith("<|im_start|>assistant\n")}
        output.write_text(json.dumps(result, indent=2) + "\n")
        print(json.dumps(result, indent=2))
    finally:
        for handle in handles:
            handle.remove()


def main():
    p = argparse.ArgumentParser()
    p.add_argument("phase", choices=("freeze", "bf16", "fp16", "minimal", "corrected", "gate", "audit"))
    p.add_argument("--precision", choices=("bf16", "fp16"), default="fp16")
    args = p.parse_args()
    if args.phase == "freeze":
        freeze()
    elif args.phase == "minimal":
        run("fp16", "minimal")
    elif args.phase == "corrected":
        corrected_generate()
    elif args.phase == "gate":
        gate()
    elif args.phase == "audit":
        audit(args.precision)
    else:
        run(args.phase, "original")


if __name__ == "__main__":
    main()
