"""Simple news sentiment aggregation."""

from __future__ import annotations

from tools.web_search import web_search

POSITIVE = {"growth", "improved", "strong", "surged", "resilient", "profitability", "demand", "upside"}
NEGATIVE = {"risk", "pressure", "scrutiny", "weakness", "competition", "controls", "volatile", "concerns"}


def news_sentiment(query: str, num_articles: int = 8, lookback_days: int = 30) -> dict:
    results = web_search(query, num_results=num_articles)["results"]
    score = 0
    summaries = []
    for item in results:
        text = item["snippet"].lower()
        score += sum(word in text for word in POSITIVE)
        score -= sum(word in text for word in NEGATIVE)
        summaries.append(item["snippet"])
    label = "positive" if score > 1 else "negative" if score < -1 else "mixed"
    return {
        "query": query,
        "lookback_days": lookback_days,
        "overall_sentiment": label,
        "sentiment_score": score,
        "article_summaries": summaries,
        "source": "offline_sentiment_model",
        "confidence": 0.58,
    }
