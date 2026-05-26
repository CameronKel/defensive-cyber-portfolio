"""Policy DSL and evaluation engine.

A Policy is a list of Rules. Each Rule is checked in order. Each Rule contains:
  - effect: ALLOW or DENY
  - applies_when: a callable taking (Principal, Resource, action) and returning bool

Evaluation outcome:
  - If any DENY rule matches, the result is DENY (explicit deny wins).
  - Otherwise, if any ALLOW rule matches, the result is ALLOW.
  - Otherwise, the result is DENY (deny-by-default).
"""

from __future__ import annotations

import logging
from collections.abc import Callable
from dataclasses import dataclass
from enum import Enum

from .principal import Principal
from .resource import Resource

logger = logging.getLogger(__name__)


class Effect(Enum):
    ALLOW = "allow"
    DENY = "deny"


# A predicate is a callable: (principal, resource, action) -> bool.
Predicate = Callable[[Principal, Resource, str], bool]


@dataclass(frozen=True)
class Rule:
    name: str
    effect: Effect
    applies_when: Predicate


@dataclass(frozen=True)
class Decision:
    effect: Effect
    matched_rule: str | None
    reason: str


class PolicyEngine:
    """Evaluates a list of rules under deny-by-default semantics."""

    def __init__(self, rules: list[Rule]) -> None:
        self._rules: list[Rule] = list(rules)

    def evaluate(
        self,
        principal: Principal | None,
        resource: Resource | None,
        action: str,
    ) -> Decision:
        # Missing principal or resource → deny.
        if principal is None:
            decision = Decision(Effect.DENY, None, "no_principal")
            self._audit(principal, resource, action, decision)
            return decision
        if resource is None:
            decision = Decision(Effect.DENY, None, "no_resource")
            self._audit(principal, resource, action, decision)
            return decision

        # First pass: explicit DENY wins regardless of position.
        for rule in self._rules:
            if rule.effect is Effect.DENY and self._safe_check(
                rule, principal, resource, action
            ):
                decision = Decision(Effect.DENY, rule.name, "explicit_deny")
                self._audit(principal, resource, action, decision)
                return decision

        # Second pass: any ALLOW grants access.
        for rule in self._rules:
            if rule.effect is Effect.ALLOW and self._safe_check(
                rule, principal, resource, action
            ):
                decision = Decision(Effect.ALLOW, rule.name, "matched_allow")
                self._audit(principal, resource, action, decision)
                return decision

        # No rule matched → deny by default.
        decision = Decision(Effect.DENY, None, "deny_by_default")
        self._audit(principal, resource, action, decision)
        return decision

    @staticmethod
    def _safe_check(
        rule: Rule,
        principal: Principal,
        resource: Resource,
        action: str,
    ) -> bool:
        try:
            return bool(rule.applies_when(principal, resource, action))
        except Exception as exc:  # pylint: disable=broad-except
            # A failing predicate must NOT result in an accidental allow.
            logger.warning(
                "Predicate raised in rule %s: %s — treating as no-match.",
                rule.name,
                exc,
            )
            return False

    @staticmethod
    def _audit(
        principal: Principal | None,
        resource: Resource | None,
        action: str,
        decision: Decision,
    ) -> None:
        logger.info(
            "access decision principal=%s resource=%s action=%s effect=%s rule=%s reason=%s",
            principal.principal_id if principal else "<none>",
            f"{resource.resource_type}:{resource.resource_id}" if resource else "<none>",
            action,
            decision.effect.value,
            decision.matched_rule,
            decision.reason,
        )
