"""Threat intelligence module — ingest IOC feeds and serve sub-millisecond lookups."""

from .api import ThreatIntelAPI
from .feeds import FeedAdapter, FeodoTrackerAdapter, MISPCommunityAdapter, URLhausAdapter
from .ioc import IOC, IOCType, Match
from .scheduler import FeedScheduler
from .store import IndicatorStore

__all__ = [
    "FeedAdapter",
    "FeedScheduler",
    "FeodoTrackerAdapter",
    "IOC",
    "IOCType",
    "IndicatorStore",
    "MISPCommunityAdapter",
    "Match",
    "ThreatIntelAPI",
    "URLhausAdapter",
]
