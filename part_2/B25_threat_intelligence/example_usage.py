"""End-to-end example: pull feeds, start scheduler, query the API.

Run: python example_usage.py
Requires network access to abuse.ch.
"""

from __future__ import annotations

import asyncio
import logging

from threat_intel import (
    FeedScheduler,
    FeodoTrackerAdapter,
    IndicatorStore,
    ThreatIntelAPI,
    URLhausAdapter,
)

logger = logging.getLogger(__name__)


async def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")

    store = IndicatorStore()
    feeds = [
        URLhausAdapter(),
        FeodoTrackerAdapter(),
    ]
    scheduler = FeedScheduler(feeds, store, refresh_seconds=3600)

    # Do an initial blocking refresh so the store is populated before queries.
    logger.info("initial feed refresh ...")
    await scheduler.refresh_once()

    api = ThreatIntelAPI(store)

    logger.info("loaded counts by source: %s", api.stats())

    # Sample queries (these will only match if these specific IOCs are currently
    # listed; in normal operation the queries come from your IDS, proxy, etc.)
    test_ips = ["1.2.3.4", "8.8.8.8"]
    for ip in test_ips:
        match = api.check_ip(ip)
        if match is not None:
            logger.warning(
                "IP %s matched feed=%s confidence=%d tags=%s",
                ip,
                match.ioc.source,
                match.ioc.confidence,
                sorted(match.ioc.tags),
            )
        else:
            logger.info("IP %s clean", ip)


if __name__ == "__main__":
    asyncio.run(main())
