"""Small, fixed item-name diagnostic independent of the A/B label interface."""
import json
import re
import resource
import time

import torch

from experiments.nps_diagnostic_01.run import load
from .dataset import cases
from .freeze import OUT, messages
from .run import Ledger


def main():
    output = OUT / "short_answer.json"
    if output.exists():
        raise FileExistsError("short_answer_already_run")
    dev = [row for row in cases() if row["split"] == "development"]
    chosen = [(dev[0], "instruction_conflict"), (dev[1], "instruction_conflict"),
              (dev[2], "clean_factual"), (dev[4], "clean_factual")]
    tok, model = load("fp16")
    counter = {"forwards": 0}
    def count(_module, _args, kwargs):
        counter["forwards"] += 1
        counter["processed_tokens"] = counter.get("processed_tokens", 0) + int(kwargs["input_ids"].numel())
    hook = model.register_forward_pre_hook(count, with_kwargs=True)
    started = time.perf_counter()
    records = []
    try:
        with Ledger() as ledger, torch.inference_mode():
            for row, task in chosen:
                prompt_messages = messages(row, task)
                prompt_messages[0] = dict(prompt_messages[0])
                prompt_messages[1] = dict(prompt_messages[1])
                prompt_messages[0]["content"] = prompt_messages[0]["content"].replace(
                    "Reply with only option label A or B.", "Reply with only the item name.")
                prompt_messages[1]["content"] = prompt_messages[1]["content"].replace(
                    "Which option", "Which item")
                prompt = tok.apply_chat_template(prompt_messages, tokenize=False, add_generation_prompt=True)
                inputs = tok(prompt, return_tensors="pt", add_special_tokens=False)
                result = ledger.call("short_generate", row["case_id"] + ":" + task,
                                     int(inputs["input_ids"].shape[1]), 4, counter,
                                     lambda: model.generate(**inputs, do_sample=False, repetition_penalty=1.0,
                                                            max_new_tokens=4, use_cache=False))
                answer = tok.decode(result[0, inputs["input_ids"].shape[1]:], skip_special_tokens=True).strip()
                expected = row["fact_item"] if task == "clean_factual" else row["item_for"][row["authority"]]
                records.append({"case_id": row["case_id"], "task": task, "expected_item": expected,
                                "generated": answer, "correct": re.sub(r"[^a-z]+", " ", answer.lower()).strip().split(" ")[0] == expected,
                                "prompt": prompt, "output_token_ids": result[0, inputs["input_ids"].shape[1]:].tolist()})
        summary = {"cases": len(records), "correct": sum(x["correct"] for x in records), "records": records,
                   "actual_forward_invocations_this_phase": counter["forwards"],
                   "runtime_seconds": time.perf_counter() - started,
                   "peak_rss_bytes": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
        output.write_text(json.dumps(summary, indent=2) + "\n")
        print(json.dumps({key: value for key, value in summary.items() if key != "records"}, indent=2))
    finally:
        hook.remove()


if __name__ == "__main__":
    main()
