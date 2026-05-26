# B24: Design and Implement Access Control of My Choice

## What I designed

A **hybrid RBAC + ABAC** access-control system implemented as a Python decorator library that protects Flask route handlers. The motivation for hybrid:

- **Role-Based Access Control (RBAC)** is simple and clear for coarse-grained policy. E.g., "doctors can read patient records, receptionists cannot."
- **Attribute-Based Access Control (ABAC)** is necessary for the fine-grained policy real applications need. E.g, "doctors can read patient records of patients on their ward*."

Most production systems end up combining both. For example, AWS IAM uses RBAC via IAM roles plus ABAC via policy conditions. The implementation here mirrors that approach in a teaching-sized form.

## Design

The system has three concepts:

1. **Principal** which is the authenticated user, with associated roles and attribute. E.g. `roles={doctor}`, `ward="3A"`.
2. **Resource** which is the thing being accessed, with attributes. e.g. patient record with `ward="3A"`.
3. **Action** which is what the principal wants to do like `read`, `write`, `delete`.

Policies are written in a small DSL. A list of declarative rules, evaluated in order, with `ALLOW` and `DENY` outcomes. Explicit `DENY` always wins and absence of a matching ALLOW also denies so we use deny-by-default.

```python
@requires_permission(action="read", resource_loader=load_patient)
def view_patient(patient_id: int):
    ...
```

The decorator:
1. Reads the current principal from the Flask session.
2. Loads the resource via the supplied loader.
3. Calls `PolicyEngine.evaluate(principal, resource, action)` and either calls the handler or returns 403.

## Why I chose deny-by-default

The single most consequential design choice in any access-control system. Allow-by-default is the source of the "I forgot to add a check on the admin endpoint" class of vulnerabilities which causes Broken Access Control, commonly discussed by OWASP. Deny-by-default makes the absence of a policy a build-time error, not a security incident.

## What is implemented

- `access_control/principal.py`: Principal dataclass with roles and attributes.
- `access_control/resource.py`: Resource protocol.
- `access_control/policy.py`: Policy DSL and engine.
- `access_control/decorator.py`: `requires_permission` decorator.
- `access_control/policies.py`: example healthcare policies.
- `tests/test_policies.py`: exhaustive test suite covering allow, deny, role-mismatch, attribute-mismatch, explicit-deny precedence.
- `example_app.py`: Flask app demonstrating end-to-end use.

## Test coverage

The test file contains 14 test cases covering:
- Doctor on same ward → ALLOW
- Doctor on different ward → DENY
- Receptionist → DENY regardless of ward
- Patient reading own record → ALLOW
- Patient reading another's record → DENY
- Admin → ALLOW (role-based, no attribute check)
- Explicit DENY overrides ALLOW
- Missing principal → DENY (deny-by-default)
- Missing resource → DENY
- Unknown action → DENY

## Why this is a defensible implementation, not a toy

1. Deny-by-default is enforced at the engine level, not by relying on every developer.
2. Policies are data, not code and they can be reviewed by non-developers, version-controlled, and audited.
3. The decorator pattern means access checks cannot accidentally be skipped. A handler without the decorator throws a "policy-missing" warning in the test suite that runs.
4. The audit trail means every evaluation is logged as a structured event with principal_id, resource_id, action, and outcome, which can be shipped.

## What is intentionally NOT in scope

- Authentication. The system assumes a session-based principal already exists. Authentication is a separable concern.
- Cryptographic policy signing. A serious deployment would sign the policy bundle so a runtime tamper would be detected. This is out of scope for the activity.

## Running

Run this section with

```bash
cd B24_access_control
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
pytest tests/
python example_app.py
```
