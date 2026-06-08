"""SEC EDGAR retrieval facade.

The live EDGAR integration can be added behind this function. The offline
version returns filing-style excerpts with conservative source labels.
"""

from __future__ import annotations

from tools._data import company_or_error


def sec_filing_search(ticker: str, filing_type: str = "10-K", year: int | None = None) -> dict:
    key, company = company_or_error(ticker)
    risks = [
        "Competitive intensity may reduce growth or margins.",
        "Macroeconomic weakness can delay customer spending.",
        "Cybersecurity, privacy, and regulatory obligations may increase cost and liability.",
    ]
    if key == "TSLA":
        risks.extend(["EV pricing pressure can reduce automotive gross margin.", "Autonomous driving claims face regulatory and litigation risk."])
    if key == "NVDA":
        risks.extend(["Export controls can limit sales into restricted markets.", "A small number of cloud customers may account for a large share of demand."])
    if key == "PLTR":
        risks.extend(["Government contract timing can create revenue volatility.", "High valuation increases sensitivity to growth disappointments."])
    text = f"{company.get('name', key)} {filing_type} excerpt: {company.get('description', '')} Key risk factors include " + "; ".join(risks)
    return {
        "ticker": key,
        "filing_type": filing_type,
        "year": year,
        "filing_date": f"{year or 2025}-02-15",
        "accession_number": f"{key.lower()}-{filing_type.lower().replace(' ', '')}-{year or 2025}",
        "text": text,
        "risk_factors": risks,
        "source": "sec_edgar_offline_fixture",
        "confidence": 0.9,
    }
