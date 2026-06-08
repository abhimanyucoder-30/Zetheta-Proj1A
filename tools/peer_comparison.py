"""Peer comparison tool."""

from __future__ import annotations

from tools._data import companies, company_or_error


def peer_comparison(ticker: str, num_peers: int = 3, metrics: list[str] | None = None) -> dict:
    key, company = company_or_error(ticker)
    metrics = metrics or ["revenue_growth_pct", "operating_margin_pct", "free_cash_flow_usd_bn"]
    sector = company.get("sector")
    peers = []
    for peer_ticker, peer in companies().items():
        if peer_ticker == key:
            continue
        if peer.get("sector") == sector or key in {"AMZN", "MSFT", "GOOGL"}:
            peers.append(peer_ticker)
    peers = peers[:num_peers]
    rows = []
    for candidate in [key, *peers]:
        data = companies()[candidate]
        rows.append({"ticker": candidate, "name": data["name"], **{m: data.get("financials", {}).get(m) for m in metrics}})
    return {"ticker": key, "metrics": metrics, "comparison": rows, "source": "offline_peer_fixture", "confidence": 0.7}
