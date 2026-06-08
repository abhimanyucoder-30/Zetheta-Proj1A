"""Conflict resolution using explicit source reliability hierarchy."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

SOURCE_RELIABILITY = {
    "sec_edgar_offline_fixture": 0.95,
    "offline_financial_fixture": 0.82,
    "offline_company_profile": 0.78,
    "offline_earnings_fixture": 0.72,
    "offline_peer_fixture": 0.7,
    "offline_search_fixture": 0.58,
    "offline_sentiment_model": 0.52,
}


@dataclass
class ConflictResolution:
    field: str
    selected_value: Any
    rationale: str
    confidence: float
    alternatives: list[Any]


class ConflictResolver:
    def resolve_numeric(self, field: str, candidates: list[dict[str, Any]]) -> ConflictResolution:
        ranked = sorted(candidates, key=lambda item: SOURCE_RELIABILITY.get(item.get("source", ""), item.get("confidence", 0.5)), reverse=True)
        selected = ranked[0]
        alternatives = [item.get("value") for item in ranked[1:]]
        return ConflictResolution(
            field=field,
            selected_value=selected.get("value"),
            rationale=f"Selected {selected.get('source')} because it has the highest configured reliability for {field}.",
            confidence=SOURCE_RELIABILITY.get(selected.get("source", ""), selected.get("confidence", 0.5)),
            alternatives=alternatives,
        )
