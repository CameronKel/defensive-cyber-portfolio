"""Resource: the object being acted upon in an access-control evaluation."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class Resource:
    """A protected object.

    `resource_type` is a discriminator (e.g. "patient_record", "invoice").
    `attributes` are fine-grained ABAC properties.
    """

    resource_id: str
    resource_type: str
    attributes: dict[str, Any] = field(default_factory=dict)
