"""Tests for the IndicatorStore."""

from __future__ import annotations

from datetime import datetime, timezone

from threat_intel import IOC, IOCType, IndicatorStore


def make_ioc(value: str, ioc_type: IOCType, source: str = "test") -> IOC:
    now = datetime.now(timezone.utc)
    return IOC(
        value=value,
        ioc_type=ioc_type,
        source=source,
        first_seen=now,
        last_seen=now,
        confidence=80,
        tags=frozenset(),
    )


def test_replace_then_lookup_hits() -> None:
    store = IndicatorStore()
    store.replace([make_ioc("1.2.3.4", IOCType.IP)])
    match = store.lookup("1.2.3.4", IOCType.IP)
    assert match is not None
    assert match.ioc.value == "1.2.3.4"


def test_lookup_miss() -> None:
    store = IndicatorStore()
    store.replace([make_ioc("1.2.3.4", IOCType.IP)])
    assert store.lookup("9.9.9.9", IOCType.IP) is None


def test_lookup_is_case_insensitive_for_domain() -> None:
    store = IndicatorStore()
    store.replace([make_ioc("example.com", IOCType.DOMAIN)])
    assert store.lookup("EXAMPLE.COM", IOCType.DOMAIN) is not None


def test_replace_clears_previous_snapshot() -> None:
    store = IndicatorStore()
    store.replace([make_ioc("1.2.3.4", IOCType.IP)])
    store.replace([make_ioc("5.6.7.8", IOCType.IP)])
    assert store.lookup("1.2.3.4", IOCType.IP) is None
    assert store.lookup("5.6.7.8", IOCType.IP) is not None


def test_by_source_counts() -> None:
    store = IndicatorStore()
    store.replace(
        [
            make_ioc("1.2.3.4", IOCType.IP, source="feed-a"),
            make_ioc("5.6.7.8", IOCType.IP, source="feed-a"),
            make_ioc("example.com", IOCType.DOMAIN, source="feed-b"),
        ]
    )
    counts = store.by_source()
    assert counts["feed-a"] == 2
    assert counts["feed-b"] == 1
