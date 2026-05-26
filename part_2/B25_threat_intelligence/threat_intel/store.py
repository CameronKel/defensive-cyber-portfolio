"""In-memory indicator store with atomic snapshot swap.

Design constraint: reads must be lock-free. Writes happen on a background
task that rebuilds a snapshot and swaps it in atomically by replacing the
reference. CPython's dict reference assignment is atomic for this purpose
under the GIL.
"""

from __future__ import annotations

import logging
import threading
from datetime import datetime, timezone

from .ioc import IOC, IOCType, Match

logger = logging.getLogger(__name__)


class IndicatorStore:
    """Thread-safe (read-mostly) IOC store keyed by value and type."""

    def __init__(self) -> None:
        # Snapshot is a frozen dict[(IOCType, value), IOC]. Swapped on refresh.
        self._snapshot: dict[tuple[IOCType, str], IOC] = {}
        # Write lock protects refresh() against itself; reads bypass it.
        self._refresh_lock: threading.Lock = threading.Lock()

    def replace(self, indicators: list[IOC]) -> int:
        """Atomically replace the snapshot. Returns count of indicators stored."""
        with self._refresh_lock:
            new_snapshot: dict[tuple[IOCType, str], IOC] = {}
            for indicator in indicators:
                key = (indicator.ioc_type, indicator.value.lower())
                existing = new_snapshot.get(key)
                if existing is None or indicator.last_seen > existing.last_seen:
                    new_snapshot[key] = indicator
            self._snapshot = new_snapshot  # atomic reference swap
            logger.info("store replaced with %d indicators", len(new_snapshot))
            return len(new_snapshot)

    def lookup(self, value: str, ioc_type: IOCType) -> Match | None:
        snapshot = self._snapshot  # capture reference once
        key = (ioc_type, value.lower())
        ioc = snapshot.get(key)
        if ioc is None:
            return None
        return Match(
            ioc=ioc,
            query_value=value,
            matched_at=datetime.now(timezone.utc),
        )

    def size(self) -> int:
        return len(self._snapshot)

    def by_source(self) -> dict[str, int]:
        snapshot = self._snapshot
        counts: dict[str, int] = {}
        for ioc in snapshot.values():
            counts[ioc.source] = counts.get(ioc.source, 0) + 1
        return counts
