"""Web search facade with deterministic offline snippets."""

from __future__ import annotations

from tools._data import companies, notes


def web_search(query: str, num_results: int = 10, date_range: str | None = None) -> dict:
    query_l = query.lower()
    hits = []
    for ticker, company in companies().items():
        haystack = " ".join([ticker, company["name"], company["description"], " ".join(company.get("recent_developments", []))]).lower()
        if any(term in haystack for term in query_l.replace("(", " ").replace(")", " ").split()):
            hits.append(
                {
                    "url": f"https://example.local/research/{ticker.lower()}",
                    "title": f"{company['name']} research snapshot",
                    "snippet": "; ".join(company.get("recent_developments", [])[:2]),
                    "ticker": ticker,
                }
            )
    if not hits:
        for item in notes()[:num_results]:
            hits.append({"url": f"https://example.local/notes/{item['ticker'].lower()}", "title": f"{item['ticker']} research note", "snippet": item["content"], "ticker": item["ticker"]})
    return {"query": query, "date_range": date_range, "results": hits[:num_results], "source": "offline_search_fixture", "confidence": 0.62}
