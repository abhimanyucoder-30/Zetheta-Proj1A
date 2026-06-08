"""Company profile tool."""

from __future__ import annotations

from tools._data import company_or_error


def company_profile(ticker: str) -> dict:
    key, company = company_or_error(ticker)
    return {
        "ticker": key,
        "name": company.get("name"),
        "sector": company.get("sector"),
        "industry": company.get("industry"),
        "market_cap_usd_bn": company.get("market_cap_usd_bn"),
        "executives": company.get("executives", []),
        "description": company.get("description"),
        "recent_developments": company.get("recent_developments", []),
        "source": "offline_company_profile",
        "confidence": 0.78,
    }
