"""Tests for the access-control library.

Run with: pytest tests/

These are exhaustive in the sense that they cover every branch of the policy
engine's deny-by-default semantics, including the cases that are most likely
to be misconfigured in real deployments.
"""

from __future__ import annotations

from access_control import (
    Effect,
    Principal,
    Resource,
    build_healthcare_engine,
)


def make_doctor(ward: str) -> Principal:
    return Principal(
        principal_id="dr-smith",
        roles=frozenset({"doctor"}),
        attributes={"ward": ward},
    )


def make_receptionist() -> Principal:
    return Principal(
        principal_id="recep-1",
        roles=frozenset({"receptionist"}),
    )


def make_admin() -> Principal:
    return Principal(
        principal_id="admin-1",
        roles=frozenset({"admin"}),
    )


def make_patient(patient_id: str) -> Principal:
    return Principal(
        principal_id=patient_id,
        roles=frozenset({"patient"}),
    )


def make_record(
    record_id: str,
    ward: str,
    patient_id: str,
    lockdown: bool = False,
) -> Resource:
    return Resource(
        resource_id=record_id,
        resource_type="patient_record",
        attributes={
            "ward": ward,
            "patient_id": patient_id,
            "lockdown_for_audit": lockdown,
        },
    )


# ---- ALLOW cases ----------------------------------------------------------


def test_doctor_same_ward_can_read() -> None:
    engine = build_healthcare_engine()
    decision = engine.evaluate(make_doctor("3A"), make_record("r1", "3A", "p1"), "read")
    assert decision.effect is Effect.ALLOW


def test_doctor_same_ward_can_write() -> None:
    engine = build_healthcare_engine()
    decision = engine.evaluate(make_doctor("3A"), make_record("r1", "3A", "p1"), "write")
    assert decision.effect is Effect.ALLOW


def test_admin_can_read_any_record() -> None:
    engine = build_healthcare_engine()
    decision = engine.evaluate(make_admin(), make_record("r1", "ICU", "p1"), "read")
    assert decision.effect is Effect.ALLOW


def test_patient_can_read_own_record() -> None:
    engine = build_healthcare_engine()
    decision = engine.evaluate(
        make_patient("p1"), make_record("r1", "3A", "p1"), "read"
    )
    assert decision.effect is Effect.ALLOW


# ---- DENY cases -----------------------------------------------------------


def test_doctor_different_ward_denied() -> None:
    engine = build_healthcare_engine()
    decision = engine.evaluate(
        make_doctor("3A"), make_record("r1", "ICU", "p1"), "read"
    )
    assert decision.effect is Effect.DENY


def test_receptionist_denied_regardless_of_ward() -> None:
    engine = build_healthcare_engine()
    decision = engine.evaluate(
        make_receptionist(), make_record("r1", "3A", "p1"), "read"
    )
    assert decision.effect is Effect.DENY


def test_patient_cannot_read_others_record() -> None:
    engine = build_healthcare_engine()
    decision = engine.evaluate(
        make_patient("p1"), make_record("r2", "3A", "p2"), "read"
    )
    assert decision.effect is Effect.DENY


def test_patient_cannot_write_own_record() -> None:
    engine = build_healthcare_engine()
    decision = engine.evaluate(
        make_patient("p1"), make_record("r1", "3A", "p1"), "write"
    )
    assert decision.effect is Effect.DENY


def test_unknown_action_denied() -> None:
    engine = build_healthcare_engine()
    decision = engine.evaluate(
        make_doctor("3A"), make_record("r1", "3A", "p1"), "delete"
    )
    assert decision.effect is Effect.DENY


# ---- Explicit DENY precedence --------------------------------------------


def test_lockdown_denies_doctor_write_even_on_same_ward() -> None:
    engine = build_healthcare_engine()
    decision = engine.evaluate(
        make_doctor("3A"),
        make_record("r1", "3A", "p1", lockdown=True),
        "write",
    )
    assert decision.effect is Effect.DENY
    assert decision.matched_rule == "deny_writes_during_audit_lockdown"


def test_lockdown_denies_admin_too() -> None:
    """Explicit deny beats admin allow — this is the whole point of explicit deny."""
    engine = build_healthcare_engine()
    decision = engine.evaluate(
        make_admin(),
        make_record("r1", "3A", "p1", lockdown=True),
        "write",
    )
    assert decision.effect is Effect.DENY


# ---- Deny-by-default ------------------------------------------------------


def test_no_principal_denied() -> None:
    engine = build_healthcare_engine()
    decision = engine.evaluate(None, make_record("r1", "3A", "p1"), "read")
    assert decision.effect is Effect.DENY
    assert decision.reason == "no_principal"


def test_no_resource_denied() -> None:
    engine = build_healthcare_engine()
    decision = engine.evaluate(make_doctor("3A"), None, "read")
    assert decision.effect is Effect.DENY
    assert decision.reason == "no_resource"


def test_unknown_role_denied() -> None:
    engine = build_healthcare_engine()
    weird = Principal(
        principal_id="x", roles=frozenset({"intern"}), attributes={"ward": "3A"}
    )
    decision = engine.evaluate(weird, make_record("r1", "3A", "p1"), "read")
    assert decision.effect is Effect.DENY
    assert decision.reason == "deny_by_default"
