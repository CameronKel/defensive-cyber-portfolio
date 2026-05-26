"""Example healthcare-domain policies.

These are deliberately small and readable. In production, policies would live
in a versioned YAML file, signed and audited separately. The point of having
them as code here is testability.
"""

from __future__ import annotations

from .policy import Effect, PolicyEngine, Rule
from .principal import Principal
from .resource import Resource


def _is_admin(principal: Principal, _resource: Resource, _action: str) -> bool:
    return principal.has_role("admin")


def _doctor_on_same_ward(
    principal: Principal, resource: Resource, action: str
) -> bool:
    if not principal.has_role("doctor"):
        return False
    if resource.resource_type != "patient_record":
        return False
    if action not in {"read", "write"}:
        return False
    principal_ward = principal.attributes.get("ward")
    resource_ward = resource.attributes.get("ward")
    return principal_ward is not None and principal_ward == resource_ward


def _patient_own_record(
    principal: Principal, resource: Resource, action: str
) -> bool:
    if not principal.has_role("patient"):
        return False
    if resource.resource_type != "patient_record":
        return False
    if action != "read":
        return False
    return principal.principal_id == resource.attributes.get("patient_id")


def _on_emergency_lockdown(
    _principal: Principal, resource: Resource, _action: str
) -> bool:
    # Even doctors are denied write access when the record is flagged for review.
    return bool(resource.attributes.get("lockdown_for_audit"))


def build_healthcare_engine() -> PolicyEngine:
    rules: list[Rule] = [
        # Explicit DENY rules are evaluated first.
        Rule(
            name="deny_writes_during_audit_lockdown",
            effect=Effect.DENY,
            applies_when=_on_emergency_lockdown,
        ),
        # ALLOW rules.
        Rule(
            name="admin_full_access",
            effect=Effect.ALLOW,
            applies_when=_is_admin,
        ),
        Rule(
            name="doctor_on_same_ward",
            effect=Effect.ALLOW,
            applies_when=_doctor_on_same_ward,
        ),
        Rule(
            name="patient_reads_own_record",
            effect=Effect.ALLOW,
            applies_when=_patient_own_record,
        ),
    ]
    return PolicyEngine(rules)
