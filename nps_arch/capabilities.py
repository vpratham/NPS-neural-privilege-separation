"""Immutable application-owned capability inputs for experimental routing."""
from dataclasses import dataclass


@dataclass(frozen=True)
class SourcePermission:
    source_id: str
    operation: str
    processing_allowed: bool = False
    delegation_allowed: bool = False

    def __post_init__(self):
        if not self.source_id or not self.operation:
            raise ValueError("empty_capability_scope")


@dataclass(frozen=True)
class NeuralCapability:
    task_id: str
    operation: str
    grants: tuple[SourcePermission, ...] = ()

    def __post_init__(self):
        if not self.task_id or not self.operation:
            raise ValueError("empty_task_scope")
        if len({(grant.source_id, grant.operation) for grant in self.grants}) != len(self.grants):
            raise ValueError("duplicate_capability_scope")

    def permission(self, source_id: str) -> SourcePermission:
        return next((grant for grant in self.grants if grant.source_id == source_id and
                     grant.operation == self.operation), SourcePermission(source_id, self.operation))
