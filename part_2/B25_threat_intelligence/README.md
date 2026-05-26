# B25: Design and Implement a Threat Intelligence Module

## What this is

A Python module that ingests indicators of compromise from public threat intelligence feeds, normalises them into a common schema, and exposes a query API so that other systems can ask "is this IP/domain/hash known-malicious?" in <1 ms.

The design priorities, in order:
1. **Honest about feed quality.** Public feeds vary wildly with some are actively curated, some are 80% stale, some have false-positive rates that make them dangerous to enforce on. The module exposes feed quality metadata, not just IOCs.
2. **Composable.** A new feed is a single class implementing the `FeedAdapter` protocol and no engine changes needed.
3. **Operationally safe.** The query path is in-memory and lock-free at read time. Background refresh swaps the snapshot atomically.

## Sources

The module ships with adapters for three public feeds:

1. **Abuse.ch URLhaus** gives malicious URLs and the malware they distribute. High curation quality. CSV download with hourly refresh.
2. **Abuse.ch Feodo Tracker** has botnet C2 IPs. High quality. JSON.
3. **MISP and OpenCTI public communities** has STIX 2.1 over TAXII 2.1. Heterogeneous quality and requires per-community tagging.

## Architecture

```
┌──────────────────────────────────────────────────────┐
│  Scheduler (asyncio task, runs every refresh_minutes)│
│        │                                             │
│        ▼                                             │
│  FeedAdapter (URLhaus, Feodo, MISP/TAXII)            │
│        │                                             │
│        ▼                                             │
│  Normaliser → IOC objects                            │
│        │                                             │
│        ▼                                             │
│  IndicatorStore (in-memory, atomic snapshot swap)    │
│        │                                             │
│        ▼                                             │
│  Query API (sync, returns Match | None in <1ms)      │
└──────────────────────────────────────────────────────┘
```

## Files

- `threat_intel/__init__.py`
- `threat_intel/ioc.py` IOC dataclass and types
- `threat_intel/store.py` IndicatorStore with atomic snapshot
- `threat_intel/feeds.py` FeedAdapter protocol + three implementations
- `threat_intel/scheduler.py` refresh scheduler
- `threat_intel/api.py` query API
- `example_usage.py` end-to-end example
- `tests/test_store.py` unit tests

## Honest limitations

1. **In-memory store does not scale beyond ~10M IOCs.** For larger feeds, swap to RocksDB or a memory-mapped trie. The current size is fine for the three feeds shipped.
2. **No active enrichment.** The module returns "this IP appears in feed X at time T with confidence C." It does not call VirusTotal or PassiveTotal to enrich. Adding enrichment is straightforward but requires API keys and credential management not in scope here.
3. **TAXII adapter is simplified.** It handles the common case (paginated TAXII 2.1 GET) but not the full STIX-pattern matching language. A real STIX deployment uses pycti or a commercial product.
4. **No outbound rate limiting.** A poorly configured caller could hammer the query API. In production add a token bucket.

## Why a portfolio activity, not a toy

The module makes the operationally important compromise explicit: **feed quality varies, and the consumer must know which feed an IOC came from to decide whether to alert or block.** Many open-source threat-intel toys flatten all sources into one boolean "is_malicious", which is the same anti-pattern as a noisy IDS operationally useless. This module returns the source and timestamp so the consumer can apply its own policy.

## Running

TO run, run:

```bash
cd B25_threat_intelligence
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
pytest tests/ -v                          # 5 tests, no network
PYTHONPATH=. python example_usage.py      # pulls live IOCs from abuse.ch
```