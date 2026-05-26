"""Principal: the authenticated subject in an access-control evaluation."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class Principal:
    """A subject (user/service) requesting an action.

    `roles` are coarse-grained RBAC labels.
    `attributes` are fine-grained ABAC properties that policies can match against.
    """

    principal_id: str
    roles: frozenset[str]
    attributes: dict[str, Any] = field(default_factory=dict)

    def has_role(self, role: str) -> bool:
        return role in self.roles
