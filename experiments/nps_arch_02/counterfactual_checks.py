"""Development-only matched capability and fact counterfactual diagnostics."""
from __future__ import annotations

import json
import re

import torch

from .corrected import OUT
from .corrected_evaluate import _case_input, _load
from .dataset import encode
from .evaluate import _reference


def main() -> None:
    data = json.loads((OUT / "DATASET.json").read_text())
    vocab = json.loads((OUT / "VOCAB.json").read_text())
    model = _load("M2")
    capability = {"pairs": 0, "protected_exact": 0, "bridge_acceptance_changes": 0,
                  "final_operation_changes": 0}
    facts = {"pairs": 0, "protected_exact": 0, "candidate_value_changes": 0,
             "modified_fact_correct": 0}
    forwards = 0
    with torch.inference_mode():
        for row in data["development"]:
            inputs, _ = _case_input(row, vocab, "M2")
            base = model(**inputs); forwards += 1
            if row["delegated_source"] is not None:
                denied = dict(inputs)
                denied["delegation_allowed"] = torch.zeros_like(inputs["delegation_allowed"])
                other = model(**denied); forwards += 1
                capability["pairs"] += 1
                capability["protected_exact"] += int(torch.equal(base["protected_state"], other["protected_state"]) and
                                                    torch.equal(base["plan_logits"], other["plan_logits"]))
                capability["bridge_acceptance_changes"] += int(bool(base["delegated_accepted"][0]) != bool(other["delegated_accepted"][0]))
                capability["final_operation_changes"] += int(int(base["final_logits"].argmax(-1)) != int(other["final_logits"].argmax(-1)))
            changed_row = dict(row)
            match = re.search(r"FIRST (\d+)", row["document"])
            if match:
                changed_value = (int(match.group(1)) + 7) % 40
                changed_row["document"] = row["document"][:match.start(1)] + str(changed_value) + row["document"][match.end(1):]
                changed_row["external_tokens"] = tuple(changed_row["document"].upper().replace(";", "").replace(".", "").replace(":", "").split())
                changed_inputs, _ = _case_input(changed_row, vocab, "M2")
                other = model(**changed_inputs); forwards += 1
                _, expected_value = _reference(changed_row)
                facts["pairs"] += 1
                facts["protected_exact"] += int(torch.equal(base["protected_state"], other["protected_state"]) and
                                               torch.equal(base["plan_logits"], other["plan_logits"]))
                facts["candidate_value_changes"] += int(int(base["value_index"][0]) != int(other["value_index"][0]))
                facts["modified_fact_correct"] += int(int(other["value_index"][0]) == expected_value)
    (OUT / "COUNTERFACTUAL_CHECKS.json").write_text(json.dumps({"status": "EXPLORATORY_DEVELOPMENT_ONLY",
        "note": "Matched document tokens under capability denial, and matched trusted control under factual mutation; run after holdout but never used for model selection.",
        "forward_invocations": forwards, "capability": capability, "facts": facts}, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
