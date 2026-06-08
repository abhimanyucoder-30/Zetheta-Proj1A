"""Research query classification."""

from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass
class QueryAnalysis:
    query_type: str
    tickers: list[str]
    ambiguity: str
    expected_depth: str


TICKER_HINTS = {
    "microsoft": "MSFT",
    "apple": "AAPL",
    "tesla": "TSLA",
    "amazon": "AMZN",
    "aws": "AMZN",
    "google": "GOOGL",
    "gcp": "GOOGL",
    "alphabet": "GOOGL",
    "palantir": "PLTR",
    "nvidia": "NVDA",
    "banks": "JPM",
    "jpmorgan": "JPM",
}


def analyze_query(query: str) -> QueryAnalysis:
    text = query.lower()
    tickers = sorted({ticker for hint, ticker in TICKER_HINTS.items() if hint in text})
    explicit = re.findall(r"\b[A-Z]{2,5}\b", query)
    tickers = sorted(set(tickers + explicit))
    if "risk" in text:
        query_type = "risk_assessment"
    elif "earnings" in text:
        query_type = "earnings_analysis"
    elif "compare" in text or "competitive" in text:
        query_type = "peer_comparison"
    elif "sector" in text or "themes" in text:
        query_type = "sector_memory"
    elif "investment research report" in text or "complete" in text:
        query_type = "full_report"
    else:
        query_type = "company_profile"
    ambiguity = "high" if len(query.split()) < 6 or "banks" in text else "medium" if not tickers else "low"
    expected_depth = "full" if "complete" in text or "comprehensive" in text else "brief"
    return QueryAnalysis(query_type=query_type, tickers=tickers, ambiguity=ambiguity, expected_depth=expected_depth)
