"""Flask decorator that enforces access control on a route handler."""

from __future__ import annotations

import logging
from collections.abc import Callable
from functools import wraps
from typing import Any, ParamSpec, TypeVar

from flask import abort, g, request

from .policy import Effect, PolicyEngine
from .principal import Principal
from .resource import Resource

logger = logging.getLogger(__name__)


P = ParamSpec("P")
R = TypeVar("R")


def requires_permission(
    action: str,
    engine: PolicyEngine,
    resource_loader: Callable[..., Resource | None],
) -> Callable[[Callable[P, R]], Callable[P, R]]:
    """Decorator factory: enforce that `g.principal` may perform `action`.

    `resource_loader` is called with the same kwargs as the wrapped view, and
    returns the Resource being accessed (or None if it doesn't exist).
    """

    def decorator(view: Callable[P, R]) -> Callable[P, R]:
        @wraps(view)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            principal: Principal | None = getattr(g, "principal", None)
            resource: Resource | None = resource_loader(**kwargs)

            decision = engine.evaluate(principal, resource, action)
            if decision.effect is Effect.DENY:
                logger.info(
                    "denied path=%s reason=%s rule=%s",
                    request.path,
                    decision.reason,
                    decision.matched_rule,
                )
                abort(403)
            return view(*args, **kwargs)

        return wrapper

    return decorator
