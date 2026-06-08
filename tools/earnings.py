"""Earnings transcript summary tool."""

from __future__ import annotations

from tools._data import company_or_error


def earnings_transcript(ticker: str, quarter: str = "Q4", year: int = 2025) -> dict:
    key, company = company_or_error(ticker)
    financials = company.get("financials", {})
    transcript = (
        f"{company.get('name', key)} {quarter} {year} call summary. Management discussed "
        f"revenue growth of {financials.get('revenue_growth_pct', 'n/a')}%, operating margin of "
        f"{financials.get('operating_margin_pct', 'n/a')}%, and strategic priorities: "
        f"{'; '.join(company.get('recent_developments', [])[:3])}."
    )
    qa = ["Analysts focused on sustainability of growth.", "Management emphasized execution discipline and investment priorities."]
    return {"ticker": key, "quarter": quarter, "year": year, "transcript": transcript, "qa_themes": qa, "source": "offline_earnings_fixture", "confidence": 0.65}
