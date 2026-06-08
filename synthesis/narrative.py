"""Narrative threading utilities."""

from __future__ import annotations


def build_investment_threads(observations: list[dict]) -> list[str]:
    threads = []
    tickers = sorted({item.get("ticker") for item in observations if item.get("ticker")})
    if tickers:
        threads.append(f"Coverage universe: {', '.join(tickers)}.")
    if any("risk_factors" in item for item in observations):
        threads.append("Official risk disclosures are used as the anchor, then supplemented with news and management commentary.")
    if any("overall_sentiment" in item for item in observations):
        threads.append("Market tone is treated as a secondary signal because sentiment can move faster than fundamentals.")
    if any("comparison" in item for item in observations):
        threads.append("Peer comparisons normalize company narratives against growth, margin, and cash generation.")
    return threads
