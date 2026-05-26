"""Refresh scheduler: periodically poll feeds and swap the store snapshot."""

from __future__ import annotations

import asyncio
import logging

from .feeds import FeedAdapter
from .ioc import IOC
from .store import IndicatorStore

logger = logging.getLogger(__name__)


class FeedScheduler:
    """Refreshes a set of feeds on a configurable cadence."""

    def __init__(
        self,
        feeds: list[FeedAdapter],
        store: IndicatorStore,
        refresh_seconds: int = 3600,
    ) -> None:
        self._feeds: list[FeedAdapter] = list(feeds)
        self._store: IndicatorStore = store
        self._refresh_seconds: int = refresh_seconds
        self._task: asyncio.Task[None] | None = None
        self._stop_event: asyncio.Event = asyncio.Event()

    async def refresh_once(self) -> int:
        combined: list[IOC] = []
        for feed in self._feeds:
            try:
                indicators = await feed.fetch()
                combined.extend(indicators)
            except Exception as exc:  # pylint: disable=broad-except
                # One failing feed must not stop the rest.
                logger.warning(
                    "feed %s failed, skipping this cycle: %s", feed.source_name, exc
                )
        return self._store.replace(combined)

    async def run(self) -> None:
        while not self._stop_event.is_set():
            await self.refresh_once()
            try:
                await asyncio.wait_for(
                    self._stop_event.wait(), timeout=self._refresh_seconds
                )
            except asyncio.TimeoutError:
                continue

    def start(self) -> None:
        if self._task is None:
            self._task = asyncio.create_task(self.run())

    async def stop(self) -> None:
        self._stop_event.set()
        if self._task is not None:
            await self._task
            self._task = None
