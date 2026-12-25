"""Small, deterministic IFC runtime for bounded tensor graphs.

The public runtime never returns its stored tensors.  Handles are opaque names
owned by one runtime instance; provenance and authorization are runtime data.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from hashlib import sha256
from typing import Any

import torch
from torch import Tensor, nn


OPS = frozenset({"linear", "relu", "residual", "concat", "pool", "layernorm", "attention", "projection", "select"})


@dataclass(frozen=True)
class Grant:
    cap_id: str
    subject: str
    sources: frozenset[str]
    destination: str
    interface: str
    dtype: str
    task: str
    policy_version: int


class Registry:
    def __init__(self, policy_version: int | str = "v1") -> None:
        self._grants: dict[str, Grant] = {}
        self._revoked: set[str] = set()
        self._epoch = 0
        self.policy_version = policy_version

    @property
    def epoch(self) -> int:
        return self._epoch

    def add(self, grant: Grant) -> None:
        if not grant.cap_id or grant.cap_id in self._grants or grant.policy_version != self.policy_version:
            raise ValueError("duplicate_or_empty_capability")
        self._grants[grant.cap_id] = grant
        self._epoch += 1

    def revoke(self, cap_id: str) -> None:
        if cap_id not in self._grants:
            raise ValueError("unknown_capability")
        self._revoked.add(cap_id)
        self._epoch += 1

    def set_policy_version(self, policy_version: int | str) -> None:
        if not policy_version or policy_version == self.policy_version:
            raise ValueError("invalid_or_unchanged_policy_version")
        self.policy_version = policy_version
        self._epoch += 1

    def grant(self, cap_id: str) -> Grant:
        if (cap_id not in self._grants or cap_id in self._revoked or
                self._grants[cap_id].policy_version != self.policy_version):
            raise PermissionError("inactive_capability")
        return self._grants[cap_id]

    def allowed(self, cap_id: str | None, subject: str, sources: frozenset[str], destination: str,
                interface: str, dtype: str, task: str) -> bool:
        if cap_id is None:
            return False
        try:
            grant = self.grant(cap_id)
        except PermissionError:
            return False
        return (grant.policy_version == self.policy_version and grant.subject == subject and sources.issubset(grant.sources) and
                grant.destination == destination and grant.interface == interface and
                grant.dtype == dtype and grant.task == task)


@dataclass(frozen=True)
class Node:
    node_id: str
    op: str
    inputs: tuple[str, ...]
    compartment: str
    output_type: str = "tensor"
    output_shape: tuple[int, ...] | None = None
    cap_id: str | None = None
    kwargs: tuple[tuple[str, Any], ...] = ()


@dataclass
class _Value:
    tensor: Tensor
    sources: frozenset[str]
    auth: frozenset[str]
    compartment: str
    epoch: int
    dtype: str


class Substrate(nn.Module):
    """Two fixed 64-wide transformer-style blocks with immutable parameters."""
    def __init__(self, seed: int = 17, dim: int = 64) -> None:
        super().__init__()
        if dim <= 0 or dim > 256 or dim % 4:
            raise ValueError("invalid_dimension")
        generator = torch.Generator().manual_seed(seed)
        self.dim, self.heads = dim, 4
        self.linear1 = nn.Linear(dim, dim, bias=False)
        self.linear2 = nn.Linear(dim, dim, bias=False)
        self.norm = nn.LayerNorm(dim)
        self.q = nn.Linear(dim, dim, bias=False)
        self.k = nn.Linear(dim, dim, bias=False)
        self.v = nn.Linear(dim, dim, bias=False)
        for parameter in self.parameters():
            parameter.data.copy_(torch.randn(parameter.shape, generator=generator, dtype=torch.float32) * 0.05)
            parameter.requires_grad_(False)
        self.eval()

        self._parameter_version = self._parameter_digest()

    def _parameter_digest(self) -> str:
        digest = sha256()
        for name, parameter in self.named_parameters():
            digest.update(name.encode())
            digest.update(parameter.detach().cpu().contiguous().numpy().tobytes())
        return digest.hexdigest()

    @property
    def parameter_version(self) -> str:
        if self._parameter_digest() != self._parameter_version:
            raise RuntimeError("immutable_parameter_version_changed")
        return self._parameter_version

    def apply(self, op: str, tensors: tuple[Tensor, ...], kwargs: dict[str, Any] | None = None) -> Tensor:
        kwargs = kwargs or {}
        if op not in OPS:
            raise ValueError("unsupported_operation")
        if not tensors:
            raise ValueError("missing_inputs")
        if any(t.dtype != torch.float32 or not torch.isfinite(t).all() for t in tensors):
            raise ValueError("invalid_tensor_dtype_or_values")
        values = tuple(t.detach().clone() for t in tensors)
        if any(t.ndim != 2 or t.shape[-1] != self.dim or t.shape[0] > 128 for t in values):
            raise ValueError("invalid_tensor_shape")
        if op == "linear": return self.linear1(values[0])
        if op == "relu": return torch.relu(values[0])
        if op == "residual":
            if len(values) != 2 or values[0].shape != values[1].shape: raise ValueError("invalid_residual")
            return values[0] + values[1]
        if op == "concat":
            if len(values) < 2 or sum(t.shape[0] for t in values) > 128: raise ValueError("invalid_concat")
            return torch.cat(values, 0)
        if op == "pool": return values[0].mean(0, keepdim=True).expand_as(values[0])
        if op == "layernorm": return self.norm(values[0])
        if op == "attention":
            q, k, v = (layer(values[0]).view(-1, self.heads, self.dim // self.heads).transpose(0, 1)
                       for layer in (self.q, self.k, self.v))
            weights = torch.softmax((q @ k.transpose(1, 2)) / (self.dim // self.heads)**0.5, dim=-1)
            return (weights @ v).transpose(0, 1).reshape_as(values[0])
        if op == "projection": return self.linear1(values[0])
        # Selector tensor is a tracked input; call-site indices are forbidden.
        if len(values) != 2 or kwargs: raise ValueError("invalid_selector")
        selector = float(values[1][0, 0])
        if not torch.isfinite(values[1][0, 0]): raise ValueError("invalid_selector")
        index = 0 if selector < 0 else min(1, values[0].shape[0] - 1)
        return values[0][index:index + 1].expand_as(values[0])


class Runtime:
    def __init__(self, substrate: Substrate, registry: Registry, mode: str, task: str = "task", subject: str = "app") -> None:
        if mode not in {"I0", "I1", "I2", "I3"}: raise ValueError("unknown_mode")
        self.substrate, self.registry, self.mode, self.task, self.subject = substrate, registry, mode, task, subject
        self._values: dict[str, _Value] = {}
        self._counter = 0
        self._cache: dict[tuple[Any, ...], str] = {}
        self.stats = {"neural_ops": 0, "cache_hits": 0, "denials": 0, "invalidations": 0, "graph_validations": 0}
        self.last_peak_intermediate_bytes = 0

    def _new_handle(self) -> str:
        self._counter += 1
        return f"v{self._counter}"

    @staticmethod
    def _dtype(tensor: Tensor) -> str:
        return str(tensor.dtype).replace("torch.", "")

    @staticmethod
    def _digest(tensor: Tensor) -> str:
        return sha256(tensor.detach().cpu().contiguous().numpy().tobytes()).hexdigest()

    def put(self, name: str, tensor: Tensor, compartment: str, label: str) -> str:
        if not name or not compartment or not label: raise ValueError("invalid_initial_value")
        if (not isinstance(tensor, Tensor) or tensor.dtype != torch.float32 or not torch.isfinite(tensor).all() or
                tensor.ndim != 2 or tensor.shape[-1] != self.substrate.dim or tensor.shape[0] > 128):
            raise ValueError("invalid_initial_tensor")
        handle = self._new_handle()
        self._values[handle] = _Value(tensor.detach().clone(), frozenset({label}), frozenset(), compartment, self.registry.epoch, self._dtype(tensor))
        return handle

    def _value(self, handle: str) -> _Value:
        value = self._values.get(handle)
        if value is None: raise ValueError("unknown_or_foreign_handle")
        # An authorization dependency means the edge that admitted this value;
        # later same-compartment processing only needs that grant to remain live.
        try:
            for cap in value.auth:
                self.registry.grant(cap)
        except PermissionError:
            self.stats["invalidations"] += 1
            raise PermissionError("stale_or_revoked_authorization")
        return value

    def read(self, handle: str) -> Tensor:
        return self._value(handle).tensor.detach().clone()

    def dependencies(self, handle: str) -> frozenset[str]: return self._value(handle).sources
    def authorization_dependencies(self, handle: str) -> frozenset[str]: return self._value(handle).auth

    def _cross_allowed(self, values: tuple[_Value, ...], destination: str, cap_id: str | None, interface: str, dtype: str) -> bool:
        cross = any(value.compartment != destination for value in values)
        if not cross or self.mode == "I0": return True
        if self.mode == "I1": return False
        sources = frozenset().union(*(value.sources for value in values))
        return self.registry.allowed(cap_id, self.subject, sources, destination, interface, dtype, self.task)

    def compute(self, op: str, inputs: tuple[str, ...], compartment: str, cap_id: str | None = None,
                kwargs: dict[str, Any] | None = None) -> str:
        if op not in OPS or not inputs or not compartment: raise ValueError("invalid_computation")
        kwargs = kwargs or {}
        values = tuple(self._value(handle) for handle in inputs)
        sources = frozenset().union(*(value.sources for value in values))
        dtype = "float32"
        if not self._cross_allowed(values, compartment, cap_id, op, dtype):
            self.stats["denials"] += 1
            raise PermissionError("prohibited_transfer")
        auth = frozenset().union(*(value.auth for value in values))
        if any(value.compartment != compartment for value in values) and self.mode != "I0": auth |= frozenset({cap_id})
        key = (self.substrate.parameter_version, op,
               tuple((self._digest(value.tensor), tuple(value.tensor.shape), value.dtype, value.sources, value.auth,
                      value.compartment) for value in values),
               compartment, cap_id, tuple(sorted(kwargs.items())), self.registry.epoch)
        cached = self._cache.get(key)
        if cached is not None:
            try:
                self._value(cached); self.stats["cache_hits"] += 1; return cached
            except PermissionError:
                self._cache.pop(key, None); self.stats["invalidations"] += 1
        with torch.inference_mode(): output = self.substrate.apply(op, tuple(value.tensor for value in values), kwargs)
        if not torch.isfinite(output).all(): raise FloatingPointError("nonfinite_output")
        self.stats["neural_ops"] += 1
        self.last_peak_intermediate_bytes = max(self.last_peak_intermediate_bytes, output.numel() * output.element_size())
        handle = self._new_handle()
        self._values[handle] = _Value(output.detach().clone(), sources, auth, compartment, self.registry.epoch, self._dtype(output))
        self._cache[key] = handle
        return handle

    def execute_graph(self, nodes: tuple[Node, ...], input_name_to_handle: dict[str, str]) -> dict[str, str]:
        from .verifier import GraphVerifier
        if self.mode == "I3":
            GraphVerifier(self.registry, self.subject, self.task).validate(nodes, input_name_to_handle, self)
            self.stats["graph_validations"] += 1
        outputs = dict(input_name_to_handle)
        for node in nodes:
            if node.node_id in outputs or node.op not in OPS or node.output_type != "tensor":
                raise ValueError("invalid_graph_node")
            handles = tuple(outputs[name] for name in node.inputs)
            result = self.compute(node.op, handles, node.compartment, node.cap_id, dict(node.kwargs))
            if node.output_shape is not None and tuple(self.read(result).shape) != node.output_shape:
                raise ValueError("declared_output_shape_mismatch")
            outputs[node.node_id] = result
        return outputs
