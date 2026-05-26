"""Access-control library."""

from .decorator import requires_permission
from .policies import build_healthcare_engine
from .policy import Decision, Effect, PolicyEngine, Rule
from .principal import Principal
from .resource import Resource

__all__ = [
    "Decision",
    "Effect",
    "PolicyEngine",
    "Principal",
    "Resource",
    "Rule",
    "build_healthcare_engine",
    "requires_permission",
]
