"""Shared offline data helpers."""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]


@lru_cache(maxsize=1)
def companies() -> dict[str, dict[str, Any]]:
    with (ROOT / "data" / "mock_financials.json").open(encoding="utf-8") as handle:
        return json.load(handle)


@lru_cache(maxsize=1)
def notes() -> list[dict[str, Any]]:
    with (ROOT / "data" / "research_notes.json").open(encoding="utf-8") as handle:
        return json.load(handle)


def normalize_ticker(ticker: str) -> str:
    aliases = {"GOOGLE": "GOOGL", "GOOG": "GOOGL", "GOOGLE CLOUD": "GOOGL", "AMAZON": "AMZN", "MICROSOFT": "MSFT", "APPLE": "AAPL", "TESLA": "TSLA", "NVIDIA": "NVDA", "PALANTIR": "PLTR"}
    key = ticker.strip().upper()
    return aliases.get(key, key)


def company_or_error(ticker: str) -> tuple[str, dict[str, Any]]:
    key = normalize_ticker(ticker)
    data = companies()
    if key not in data:
        return key, {"name": key, "description": "Company not found in offline fixture.", "financials": {}, "recent_developments": []}
    return key, data[key]
