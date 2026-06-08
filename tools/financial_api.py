"""Financial data API abstraction with offline fixture fallback."""

from __future__ import annotations

from tools._data import company_or_error


def financial_data_api(ticker: str, statement_type: str = "income_statement", period: str = "annual", years: int = 3) -> dict:
    key, company = company_or_error(ticker)
    return {
        "ticker": key,
        "statement_type": statement_type,
        "period": period,
        "years": years,
        "financials": company.get("financials", {}),
        "segments": company.get("segments", {}),
        "source": "offline_financial_fixture",
        "confidence": 0.74,
    }
