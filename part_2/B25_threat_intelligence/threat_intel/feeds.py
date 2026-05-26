"""Feed adapters: convert each external feed's wire format into IOC objects."""

from __future__ import annotations

import csv
import io
import json
import logging
from datetime import datetime, timezone
from typing import Protocol

import httpx

from .ioc import IOC, IOCType

logger = logging.getLogger(__name__)


class FeedAdapter(Protocol):
    """A feed adapter knows how to fetch its source and emit IOC objects."""

    source_name: str

    async def fetch(self) -> list[IOC]: ...


class URLhausAdapter:
    """Abuse.ch URLhaus — malicious URLs."""

    source_name: str = "abuse.ch/urlhaus"

    def __init__(self, csv_url: str = "https://urlhaus.abuse.ch/downloads/csv_recent/") -> None:
        self._csv_url: str = csv_url
        # URLhaus is considered high-curation: confidence 90 for active entries.
        self._confidence: int = 90

    async def fetch(self) -> list[IOC]:
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.get(self._csv_url)
            resp.raise_for_status()
        return self._parse(resp.text)

    def _parse(self, csv_text: str) -> list[IOC]:
        indicators: list[IOC] = []
        # URLhaus CSV has comment lines starting with '#'.
        lines = [line for line in csv_text.splitlines() if not line.startswith("#")]
        reader = csv.reader(lines)
        for row in reader:
            if len(row) < 8:
                continue
            try:
                # Schema: id, dateadded, url, url_status, last_online, threat, tags, urlhaus_link, reporter
                date_added_str = row[1].strip('"')
                url_value = row[2].strip('"')
                status = row[3].strip('"')
                threat = row[5].strip('"') if len(row) > 5 else ""
                tags_str = row[6].strip('"') if len(row) > 6 else ""
                ts = datetime.fromisoformat(date_added_str.replace(" ", "T")).replace(
                    tzinfo=timezone.utc
                )
                indicators.append(
                    IOC(
                        value=url_value,
                        ioc_type=IOCType.URL,
                        source=self.source_name,
                        first_seen=ts,
                        last_seen=ts,
                        confidence=self._confidence if status == "online" else 60,
                        tags=frozenset(
                            t.strip() for t in (threat, *tags_str.split(",")) if t.strip()
                        ),
                    )
                )
            except (ValueError, IndexError) as exc:
                logger.warning("urlhaus row skipped: %s", exc)
                continue
        logger.info("urlhaus: %d IOCs parsed", len(indicators))
        return indicators


class FeodoTrackerAdapter:
    """Abuse.ch Feodo Tracker — botnet C2 IPs."""

    source_name: str = "abuse.ch/feodo"

    def __init__(
        self,
        json_url: str = "https://feodotracker.abuse.ch/downloads/ipblocklist.json",
    ) -> None:
        self._json_url: str = json_url
        self._confidence: int = 95

    async def fetch(self) -> list[IOC]:
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.get(self._json_url)
            resp.raise_for_status()
        return self._parse(resp.json())

    def _parse(self, data: list[dict[str, object]]) -> list[IOC]:
        indicators: list[IOC] = []
        for entry in data:
            ip_value = entry.get("ip_address")
            first_seen_str = entry.get("first_seen")
            last_online_str = entry.get("last_online") or first_seen_str
            malware = entry.get("malware", "")
            if not isinstance(ip_value, str) or not isinstance(first_seen_str, str):
                continue
            try:
                first_seen = datetime.fromisoformat(
                    first_seen_str.replace(" ", "T")
                ).replace(tzinfo=timezone.utc)
                last_seen = (
                    datetime.fromisoformat(str(last_online_str).replace(" ", "T")).replace(
                        tzinfo=timezone.utc
                    )
                    if last_online_str
                    else first_seen
                )
            except ValueError:
                continue
            indicators.append(
                IOC(
                    value=ip_value,
                    ioc_type=IOCType.IP,
                    source=self.source_name,
                    first_seen=first_seen,
                    last_seen=last_seen,
                    confidence=self._confidence,
                    tags=frozenset({"botnet_c2", str(malware).lower()} - {""}),
                )
            )
        logger.info("feodo: %d IOCs parsed", len(indicators))
        return indicators


class MISPCommunityAdapter:
    """Generic MISP public-community feed adapter (JSON).

    Confidence is set per-community at construction — MISP communities vary
    enormously in curation. The CIRCL community is high-quality (~85); some
    public OSINT communities are 50.
    """

    def __init__(self, source_name: str, json_url: str, confidence: int) -> None:
        self.source_name: str = source_name
        self._json_url: str = json_url
        self._confidence: int = confidence

    async def fetch(self) -> list[IOC]:
        async with httpx.AsyncClient(timeout=60.0) as client:
            resp = await client.get(self._json_url)
            resp.raise_for_status()
        return self._parse(resp.json())

    def _parse(self, data: object) -> list[IOC]:
        # Simplified parse — real MISP events have nested structure.
        # Production code should use pymisp.
        indicators: list[IOC] = []
        if not isinstance(data, dict):
            return indicators
        events = data.get("response", [])
        if not isinstance(events, list):
            return indicators
        for event_wrapper in events:
            if not isinstance(event_wrapper, dict):
                continue
            event = event_wrapper.get("Event", {})
            attributes = event.get("Attribute", []) if isinstance(event, dict) else []
            if not isinstance(attributes, list):
                continue
            for attr in attributes:
                if not isinstance(attr, dict):
                    continue
                ioc_type = self._misp_type_to_ioc_type(str(attr.get("type", "")))
                value = attr.get("value")
                if ioc_type is None or not isinstance(value, str):
                    continue
                ts_str = attr.get("timestamp")
                try:
                    ts = (
                        datetime.fromtimestamp(int(str(ts_str)), tz=timezone.utc)
                        if ts_str
                        else datetime.now(timezone.utc)
                    )
                except ValueError:
                    ts = datetime.now(timezone.utc)
                indicators.append(
                    IOC(
                        value=value,
                        ioc_type=ioc_type,
                        source=self.source_name,
                        first_seen=ts,
                        last_seen=ts,
                        confidence=self._confidence,
                        tags=frozenset({"misp"}),
                    )
                )
        logger.info("misp(%s): %d IOCs parsed", self.source_name, len(indicators))
        return indicators

    @staticmethod
    def _misp_type_to_ioc_type(misp_type: str) -> IOCType | None:
        mapping: dict[str, IOCType] = {
            "ip-dst": IOCType.IP,
            "ip-src": IOCType.IP,
            "domain": IOCType.DOMAIN,
            "url": IOCType.URL,
            "sha256": IOCType.SHA256,
            "md5": IOCType.MD5,
        }
        return mapping.get(misp_type)
