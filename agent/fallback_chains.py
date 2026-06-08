"""Fallback chain definitions."""

from __future__ import annotations

FALLBACK_CHAINS = {
    "sec_filing_search": ["web_search", "company_profile"],
    "financial_data_api": ["company_profile", "web_search"],
    "earnings_transcript": ["web_search", "news_sentiment"],
    "web_search": ["vector_db_search"],
    "news_sentiment": ["web_search"],
    "peer_comparison": ["financial_data_api"],
}
