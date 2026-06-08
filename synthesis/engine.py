"""Multi-source synthesis engine."""

from __future__ import annotations

from synthesis.conflict_resolver import ConflictResolver
from synthesis.narrative import build_investment_threads


class SynthesisEngine:
    def __init__(self) -> None:
        self.conflicts = ConflictResolver()

    def synthesize(self, query: str, observations: list[dict]) -> dict:
        tickers = sorted({item.get("ticker") for item in observations if item.get("ticker")})
        bullets = []
        risks = []
        source_register = []
        for item in observations:
            source_register.append(item.get("source", item.get("tool", "unknown_source")))
            if item.get("description"):
                bullets.append(item["description"])
            if item.get("recent_developments"):
                bullets.extend(item["recent_developments"][:2])
            if item.get("financials"):
                financials = item["financials"]
                bullets.append(
                    "Financial snapshot: "
                    f"revenue ${financials.get('revenue_usd_bn', 'n/a')}bn, "
                    f"growth {financials.get('revenue_growth_pct', 'n/a')}%, "
                    f"operating margin {financials.get('operating_margin_pct', 'n/a')}%, "
                    f"free cash flow ${financials.get('free_cash_flow_usd_bn', 'n/a')}bn."
                )
            if item.get("segments"):
                segment_text = ", ".join(f"{name}: ${value}bn" for name, value in item["segments"].items())
                bullets.append(f"Segment mix: {segment_text}.")
            if item.get("risk_factors"):
                risks.extend(item["risk_factors"][:4])
            if item.get("overall_sentiment"):
                bullets.append(f"Recent news sentiment is {item['overall_sentiment']} with score {item['sentiment_score']}.")
            if item.get("comparison"):
                leader = max(item["comparison"], key=lambda row: row.get("operating_margin_pct") or -999)
                bullets.append(f"Peer set margin leader is {leader['ticker']} on the selected metrics.")
        threads = build_investment_threads(observations)
        bullets = self._dedupe(bullets)
        risks = self._dedupe(risks)
        return {
            "title": self._title(query, tickers),
            "executive_summary": self._paragraph(bullets[:5]) or "The evidence base is limited; conclusions should be treated as preliminary.",
            "key_findings": bullets[:10],
            "risk_assessment": risks[:8] or ["No major explicit risk factor was found in the available observations."],
            "analytical_threads": threads,
            "source_register": sorted(set(source_register)),
        }

    @staticmethod
    def _title(query: str, tickers: list[str]) -> str:
        if tickers:
            return f"Autonomous Financial Research Report: {', '.join(tickers)}"
        return f"Autonomous Financial Research Report: {query[:60]}"

    @staticmethod
    def _paragraph(items: list[str]) -> str:
        return " ".join(item.rstrip(".") + "." for item in items if item)

    @staticmethod
    def _dedupe(items: list[str]) -> list[str]:
        seen = set()
        output = []
        for item in items:
            key = item.strip().lower()
            if key and key not in seen:
                seen.add(key)
                output.append(item)
        return output
