"""Independent graph declaration verifier; it does not call Runtime policy code."""
from __future__ import annotations

from types import SimpleNamespace

from .core import Node, OPS, Registry


class GraphVerifier:
    def __init__(self, registry: Registry, subject: str, task: str) -> None:
        self.registry, self.subject, self.task = registry, subject, task

    def validate(self, nodes: tuple[Node, ...], inputs: dict[str, str], runtime) -> None:
        known = {name: runtime._value(handle) for name, handle in inputs.items()}
        for node in nodes:
            if (not node.node_id or node.node_id in known or node.op not in OPS or not node.inputs or
                    node.output_type != "tensor"):
                raise ValueError("invalid_declared_node")
            try: values = [known[name] for name in node.inputs]
            except KeyError as error: raise ValueError("undeclared_graph_dependency") from error
            sources = frozenset().union(*(value.sources for value in values))
            cross = any(value.compartment != node.compartment for value in values)
            if cross:
                grant = self.registry.grant(node.cap_id or "")
                if not (grant.policy_version == self.registry.policy_version and grant.subject == self.subject and sources.issubset(grant.sources) and
                        grant.destination == node.compartment and grant.interface == node.op and
                        grant.dtype == "float32" and grant.task == self.task):
                    raise PermissionError("verifier_prohibited_path")
            # This independent pass carries only declared conservative labels;
            # it never invokes Runtime.compute or its authorization routine.
            known[node.node_id] = SimpleNamespace(sources=sources, compartment=node.compartment)
        return True
