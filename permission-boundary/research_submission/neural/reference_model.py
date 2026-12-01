"""Executable finite reference for the NPB-Neural confidentiality argument.

This is deliberately a small mathematical model, not a Hugging Face adapter.
It makes the mask, public logical positions, cache, and tokenwise operations
explicit so that their required invariants can be tested cheaply.
"""
from __future__ import annotations

import hashlib
import math


DIM = 3


def _add(left, right):
    return tuple(a + b for a, b in zip(left, right))


def _dot(left, right):
    return sum(a * b for a, b in zip(left, right))


def _norm(vector):
    mean = sum(vector) / len(vector)
    variance = sum((value - mean) ** 2 for value in vector) / len(vector)
    return tuple((value - mean) / math.sqrt(variance + 1e-6) for value in vector)


def _value(vector):
    return (vector[1], -vector[0], vector[2] + 0.3 * vector[0])


def _feed_forward(vector):
    return (max(0.0, vector[0] + 0.25 * vector[1]),
            max(0.0, vector[1] - 0.125 * vector[0]),
            max(0.0, vector[2] + 0.1 * vector[0]))


def logical_positions(readable):
    """Public positions do not count denied slots; denied slots use position zero."""
    public_count = 0
    result = []
    for public in readable:
        if public:
            result.append(public_count)
            public_count += 1
        else:
            result.append(0)
    return tuple(result)


def allowed(readable, query, key):
    """Exact ACL: public queries see causal public keys; denied queries see self."""
    if key > query:
        return False
    return readable[query] and readable[key] or not readable[query] and key == query


def permission_rows(readable):
    return tuple(tuple(allowed(readable, query, key) for key in range(len(readable)))
                 for query in range(len(readable)))


def _embedding(token, position):
    code = sum((index + 1) * ord(char) for index, char in enumerate(token))
    return (float((code % 17) - 8) / 7.0 + position / 13.0,
            float(((code // 17) % 19) - 9) / 9.0 - position / 11.0,
            float(((code // 323) % 23) - 11) / 11.0 + position / 17.0)


def _attention(query, keys, values, legal):
    scores = [_dot(query, key) / math.sqrt(DIM) if permit else float("-inf")
              for key, permit in zip(keys, legal)]
    maximum = max(scores)
    if not math.isfinite(maximum):
        raise ValueError("every query must have an allowed key")
    weights = [math.exp(score - maximum) if math.isfinite(score) else 0.0 for score in scores]
    normalizer = sum(weights)
    return tuple(sum(weight / normalizer * value[component]
                     for weight, value in zip(weights, values))
                 for component in range(DIM))


def _layer(current, readable):
    keys = list(current)
    values = [_value(vector) for vector in current]
    result = []
    for query, vector in enumerate(current):
        attention = _attention(vector, keys, values, permission_rows(readable)[query])
        residual = _norm(_add(vector, attention))
        result.append(_norm(_add(residual, _feed_forward(residual))))
    return tuple(result)


def forward(tokens, readable, *, layers=2, positions="logical"):
    """Full causal forward pass for a finite masked transformer reference."""
    if len(tokens) != len(readable) or not tokens or any(type(value) is not bool for value in readable):
        raise ValueError("tokens and a nonempty Boolean readability layout are required")
    if positions == "logical":
        location = logical_positions(readable)
    elif positions == "physical":
        location = tuple(range(len(tokens)))
    else:
        raise ValueError("positions must be logical or physical")
    state = tuple(_embedding(token, position) for token, position in zip(tokens, location))
    for _ in range(layers):
        state = _layer(state, readable)
    return state


def forward_cached(tokens, readable, *, layers=2):
    """Equivalent append-only decoding form; cached denied states remain masked."""
    if len(tokens) != len(readable) or not tokens:
        raise ValueError("tokens and readable must have equal nonzero length")
    positions = logical_positions(readable)
    caches = [[] for _ in range(layers)]
    output = []
    for index, (token, public) in enumerate(zip(tokens, readable)):
        current = _embedding(token, positions[index])
        for layer in range(layers):
            caches[layer].append(current)
            legal = tuple(allowed(readable[:index + 1], index, key) for key in range(index + 1))
            attention = _attention(current, caches[layer], [_value(value) for value in caches[layer]], legal)
            residual = _norm(_add(current, attention))
            current = _norm(_add(residual, _feed_forward(residual)))
        output.append(current)
    return tuple(output)


class SealedPrefixCache:
    """Tiny immutable policy-prefix model for the ownership—not obedience—claim."""
    def __init__(self, prefix):
        self.prefix = tuple(tuple(vector) for vector in prefix)
        self.tail = ()
        self._seal = self._digest(self.prefix)

    @staticmethod
    def _digest(values):
        return hashlib.sha256(repr(values).encode("utf-8")).hexdigest()

    def verify(self):
        if self._digest(self.prefix) != self._seal:
            raise RuntimeError("protected policy prefix changed")

    def append(self, value, position):
        self.verify()
        if position != len(self.prefix) + len(self.tail):
            raise ValueError("cache accepts contiguous append positions only")
        self.tail += (tuple(value),)
        return self.prefix + self.tail
