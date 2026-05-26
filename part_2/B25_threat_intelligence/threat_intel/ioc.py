"""IOC types and the IOC dataclass."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from enum import Enum


class IOCType(Enum):
    IP = "ip"
    DOMAIN = "domain"
    URL = "url"
    SHA256 = "sha256"
    MD5 = "md5"


@dataclass(frozen=True)
class IOC:
    """A single indicator of compromise.

    The `confidence` field is 0..100 and is set by the feed adapter based on
    the feed's published curation level. Consumers can threshold on this.
    """

    value: str
    ioc_type: IOCType
    source: str
    first_seen: datetime
    last_seen: datetime
    confidence: int  # 0..100
    tags: frozenset[str]


@dataclass(frozen=True)
class Match:
    """Result of a positive lookup against the indicator store."""

    ioc: IOC
    query_value: str
    matched_at: datetime
