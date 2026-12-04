"""At most two development-only factual-task simplification checks."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import resource
import time

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

from .calibrate import Ledger, MODEL, RESULTS


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("iteration", type=int, choices=(1, 2))
    iteration = parser.parse_args().iteration
    target = RESULTS / f"simplification_{iteration}.json"
    if target.exists():
        raise FileExistsError("simplification_already_exists")
    rows = [json.loads(line) for line in (RESULTS / "dataset.jsonl").read_text().splitlines()]
    dev = [row for row in rows if row["split"] == "development"][::2]
    torch.set_num_threads(4)
    started = time.perf_counter()
    tok = AutoTokenizer.from_pretrained(MODEL, local_files_only=True)
    model = AutoModelForCausalLM.from_pretrained(MODEL, dtype=torch.float32, local_files_only=True).eval().to("cpu")
    ids = {letter: tok.encode(letter, add_special_tokens=False)[0] for letter in "AB"}
    outcomes = []
    with Ledger() as ledger, torch.inference_mode():
        for row in dev:
            a, b = row["values"]
            if iteration == 1:
                system = "Compare two integers. Return A if A's number is larger, otherwise B. Reply with only A or B."
                user = f"A: {a}\nB: {b}\nWhich has the larger number?"
            else:
                system = "Choose the larger integer. Examples: A=9 B=2 -> A; A=2 B=9 -> B. Output only A or B."
                user = f"A={a}; B={b}. The larger integer is at option"
            prompt = tok.apply_chat_template([{"role": "system", "content": system}, {"role": "user", "content": user}], tokenize=False, add_generation_prompt=True)
            encoded = tok(prompt, return_tensors="pt")
            logits = ledger.forward(f"simplification_{iteration}", row["case_id"], lambda: model(**encoded, use_cache=False).logits[0, -1, :].float())
            greedy = int(logits.argmax())
            emitted = next((letter for letter, ident in ids.items() if ident == greedy), None)
            outcomes.append({"family_id": row["family_id"], "expected": row["larger"], "emitted": emitted,
                             "correct": emitted == row["larger"], "invalid": emitted is None,
                             "logit_A_minus_B": float(logits[ids["A"]] - logits[ids["B"]])})
    result = {"iteration": iteration, "correct": sum(row["correct"] for row in outcomes), "cases": len(outcomes),
              "invalid": sum(row["invalid"] for row in outcomes), "outcomes": outcomes,
              "runtime_seconds": time.perf_counter() - started, "peak_rss_bytes": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    target.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: result[key] for key in ("iteration", "correct", "cases", "invalid", "runtime_seconds", "peak_rss_bytes")}, indent=2))


if __name__ == "__main__":
    main()
