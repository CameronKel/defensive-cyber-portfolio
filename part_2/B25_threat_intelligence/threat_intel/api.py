"""Public query API for consumers (IDS shippers, proxies, etc.)."""

from __future__ import annotations

import logging
from urllib.parse import urlparse

from .ioc import IOCType, Match
from .store import IndicatorStore

logger = logging.getLogger(__name__)


class ThreatIntelAPI:
    """Synchronous, lock-free query API.

    Consumers call check_ip / check_domain / check_url / check_hash and get
    a Match or None back. Lookup is O(1).
    """

    def __init__(self, store: IndicatorStore) -> None:
        self._store: IndicatorStore = store

    def check_ip(self, ip: str) -> Match | None:
        return self._store.lookup(ip, IOCType.IP)

    def check_domain(self, domain: str) -> Match | None:
        return self._store.lookup(domain.lower(), IOCType.DOMAIN)

    def check_url(self, url: str) -> Match | None:
        # Match either the exact URL or the URL's host as a domain.
        direct = self._store.lookup(url, IOCType.URL)
        if direct is not None:
            return direct
        parsed = urlparse(url)
        if parsed.hostname:
            return self.check_domain(parsed.hostname)
        return None

    def check_sha256(self, sha256: str) -> Match | None:
        return self._store.lookup(sha256.lower(), IOCType.SHA256)

    def check_md5(self, md5: str) -> Match | None:
        return self._store.lookup(md5.lower(), IOCType.MD5)

    def stats(self) -> dict[str, int]:
        """Operational stats — how many IOCs per source."""
        return self._store.by_source()
