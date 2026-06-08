"""Claim verification helper."""

from __future__ import annotations

from tools._data import companies


def fact_checker(claim: str, sources: list[str] | None = None) -> dict:
    text = claim.lower()
    evidence = []
    for ticker, company in companies().items():
        if ticker.lower() in text or company["name"].lower().split()[0] in text:
            evidence.append(f"{ticker}: fixture contains company profile and financial metrics.")
        for value in company.get("financials", {}).values():
            if isinstance(value, (int, float)) and str(round(value, 1)) in text:
                evidence.append(f"{ticker}: numerical figure {value} found in structured financial data.")
    status = "supported" if evidence else "needs_more_evidence"
    return {"claim": claim, "verification_status": status, "supporting_evidence": evidence, "sources_checked": sources or ["offline fixtures"], "confidence": 0.84 if evidence else 0.42}
