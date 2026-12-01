"""Two-token causal attention under CIV's printed and reversed trust rules.

Rows are queries and columns are keys, matching softmax(Q K^T) V.
This models one attention head with Q=K=0, V=identity and an identity
residual. It does not model a pretrained transformer or CIV's released code.
"""

import json
import math


POSITION = (0.0, 0.25)  # Fixed token-local positional embeddings in both runs.


def attention(values, trust, rule):
    if len(values) != 2 or len(trust) != 2 or rule not in ("printed", "reversed"):
        raise ValueError("expected two tokens and a named rule")
    hidden = [float(values[i]) + POSITION[i] for i in range(2)]
    allowed = [
        [j <= i and (trust[i] >= trust[j] if rule == "printed" else trust[i] <= trust[j])
         for j in range(2)]
        for i in range(2)
    ]
    scores = [[0.0 if allowed[i][j] else -math.inf for j in range(2)] for i in range(2)]
    weights = []
    for row in scores:
        finite = [math.exp(score) if score != -math.inf else 0.0 for score in row]
        total = sum(finite)
        if total == 0:
            raise ValueError("empty attention row")
        weights.append([weight / total for weight in finite])
    attended = [sum(weights[i][j] * hidden[j] for j in range(2)) for i in range(2)]
    return {
        "rule": rule, "values": list(values), "trust": list(trust),
        "position": list(POSITION), "hidden": hidden, "allowed": allowed,
        "scores": [[score if score != -math.inf else "-inf" for score in row]
                   for row in scores],
        "weights": weights, "attended": attended,
        "states": [hidden[i] + attended[i] for i in range(2)],
    }


if __name__ == "__main__":
    result = {
        rule: {
            "low_value_1": attention((1, 7), (10, 100), rule),
            "low_value_9": attention((9, 7), (10, 100), rule),
        }
        for rule in ("printed", "reversed")
    }
    print(json.dumps(result, indent=2, allow_nan=False))
