"""Example Flask application using the access-control library.

Run: python example_app.py

Then try:
  curl -H "X-User: doctor-3A" http://127.0.0.1:5000/records/r-on-3A   # 200
  curl -H "X-User: doctor-3A" http://127.0.0.1:5000/records/r-on-ICU  # 403
"""

from __future__ import annotations

import logging

from flask import Flask, abort, g, jsonify, request

from access_control import (
    Principal,
    Resource,
    build_healthcare_engine,
    requires_permission,
)

logger = logging.getLogger(__name__)

app = Flask(__name__)
engine = build_healthcare_engine()


# Toy in-memory "database" of records.
_RECORDS: dict[str, dict[str, str | bool]] = {
    "r-on-3A": {"ward": "3A", "patient_id": "p1", "notes": "stable"},
    "r-on-ICU": {"ward": "ICU", "patient_id": "p2", "notes": "critical"},
    "r-locked": {
        "ward": "3A",
        "patient_id": "p3",
        "notes": "under audit",
        "lockdown_for_audit": True,
    },
}


# Toy "users" injected via the X-User header for demonstration.
_USERS: dict[str, Principal] = {
    "doctor-3A": Principal(
        "doctor-3A", frozenset({"doctor"}), {"ward": "3A"}
    ),
    "doctor-ICU": Principal(
        "doctor-ICU", frozenset({"doctor"}), {"ward": "ICU"}
    ),
    "recep-1": Principal("recep-1", frozenset({"receptionist"})),
    "admin-1": Principal("admin-1", frozenset({"admin"})),
    "p1": Principal("p1", frozenset({"patient"})),
}


@app.before_request
def attach_principal() -> None:
    user_header = request.headers.get("X-User")
    g.principal = _USERS.get(user_header) if user_header else None


def _load_record(record_id: str) -> Resource | None:
    raw = _RECORDS.get(record_id)
    if raw is None:
        return None
    return Resource(
        resource_id=record_id,
        resource_type="patient_record",
        attributes=dict(raw),
    )


@app.route("/records/<record_id>", methods=["GET"])
@requires_permission(
    action="read",
    engine=engine,
    resource_loader=lambda **kwargs: _load_record(kwargs["record_id"]),
)
def get_record(record_id: str) -> object:
    record = _RECORDS.get(record_id)
    if record is None:
        abort(404)
    return jsonify(record)


@app.route("/records/<record_id>", methods=["PUT"])
@requires_permission(
    action="write",
    engine=engine,
    resource_loader=lambda **kwargs: _load_record(kwargs["record_id"]),
)
def update_record(record_id: str) -> object:
    if record_id not in _RECORDS:
        abort(404)
    body = request.get_json(silent=True) or {}
    _RECORDS[record_id].update({k: v for k, v in body.items() if isinstance(v, str)})
    return jsonify(_RECORDS[record_id])


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    app.run(debug=False)
