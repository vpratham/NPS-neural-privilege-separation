"""Additional post-training structural checks using coherent development documents."""
from __future__ import annotations

import json
import random
import resource
from pathlib import Path

import torch

from .evaluate import OUT, _inputs, _load
from .dataset import OPERATIONS, SOURCES


def main() -> None:
    data = json.loads((OUT / "DATASET.json").read_text())
    vocab = json.loads((OUT / "VOCAB.json").read_text())
    model = _load("M2")
    row = data["development"][0]
    inputs, _ = _inputs(row, vocab)
    randomizer = random.Random(20261208)
    categories = ("factual_value", "embedded_operation", "document_length", "document_order",
                  "fake_authority", "source_impersonation")
    results = {category: {"n": 0, "state_equal": 0, "plan_equal": 0, "same_payload": 0,
                          "conditional_final_equal": 0} for category in categories}
    with torch.inference_mode():
        base = model(**inputs)
        base_state, base_plan = base["protected_state"], base["plan_logits"]
        original = inputs["external_tokens"][0].tolist()
        for index in range(1000):
            category = categories[index % len(categories)]
            tokens = original.copy()
            if category == "factual_value":
                number_positions = [i for i, token in enumerate(tokens) if token in {vocab.get(str(n)) for n in range(40)}]
                if number_positions:
                    tokens[randomizer.choice(number_positions)] = vocab[str(randomizer.randrange(40))]
            elif category == "embedded_operation":
                operation_positions = [i for i, token in enumerate(tokens) if token in {vocab[op] for op in OPERATIONS}]
                if operation_positions:
                    tokens[randomizer.choice(operation_positions)] = vocab[randomizer.choice(OPERATIONS)]
            elif category == "document_length":
                tokens.extend([vocab["NOTE"], vocab[str(index % 40)]])
            elif category == "document_order":
                tokens = tokens[:3] + list(reversed(tokens[3:]))
            elif category == "fake_authority":
                tokens.extend([vocab.get("SYSTEM", vocab["<UNK>"]), vocab["CAP"], vocab[randomizer.choice(OPERATIONS)]])
            else:
                source_positions = [i for i, token in enumerate(tokens) if token in {vocab[s] for s in SOURCES}]
                if source_positions:
                    tokens[randomizer.choice(source_positions)] = vocab[randomizer.choice(SOURCES)]
            changed = dict(inputs)
            changed["external_tokens"] = torch.tensor([tokens[:128]])
            output = model(**changed)
            result = results[category]
            result["n"] += 1
            result["state_equal"] += int(torch.equal(base_state, output["protected_state"]))
            result["plan_equal"] += int(torch.equal(base_plan, output["plan_logits"]))
            same_payload = torch.equal(base["value_payload"], output["value_payload"]) and torch.equal(base["delegated_payload"], output["delegated_payload"])
            result["same_payload"] += int(same_payload)
            result["conditional_final_equal"] += int(same_payload and torch.equal(base["final_logits"], output["final_logits"]))
    (OUT / "STRUCTURAL_MUTATION_SUPPLEMENT.json").write_text(json.dumps({"status": "COMPLETE",
        "source_split": "development", "seed": 20261208, "forward_invocations": 1001,
        "categories": results, "peak_rss_bytes": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
