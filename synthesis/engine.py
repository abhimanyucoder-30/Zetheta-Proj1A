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
        financial_rows = []
        segment_notes = []
        management_notes = []
        sentiment_notes = []
        conflict_notes = []
        valuation_notes = []
        source_register = []
        for item in observations:
            source_register.append(item.get("source", item.get("tool", "unknown_source")))
            if item.get("description"):
                bullets.append(item["description"])
            if item.get("recent_developments"):
                bullets.extend(item["recent_developments"][:2])
            if item.get("financials"):
                financials = item["financials"]
                financial_rows.append(
                    {
                        "Ticker": item.get("ticker", "n/a"),
                        "Revenue ($bn)": financials.get("revenue_usd_bn", "n/a"),
                        "Growth (%)": financials.get("revenue_growth_pct", "n/a"),
                        "Operating Margin (%)": financials.get("operating_margin_pct", "n/a"),
                        "FCF ($bn)": financials.get("free_cash_flow_usd_bn", "n/a"),
                        "Cash-Debt ($bn)": self._net_cash(financials),
                    }
                )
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
                segment_notes.append(f"{item.get('ticker', 'Company')} segment disclosure: {segment_text}.")
            if item.get("risk_factors"):
                risks.extend(item["risk_factors"][:4])
            if item.get("overall_sentiment"):
                note = f"Recent news sentiment is {item['overall_sentiment']} with score {item['sentiment_score']}."
                bullets.append(note)
                sentiment_notes.append(note)
            if item.get("comparison"):
                leader = max(item["comparison"], key=lambda row: row.get("operating_margin_pct") or -999)
                bullets.append(f"Peer set margin leader is {leader['ticker']} on the selected metrics.")
                conflict_notes.append(f"Peer comparison suggests {leader['ticker']} has the strongest selected operating margin profile.")
            if item.get("transcript"):
                management_notes.append(item["transcript"])
            if item.get("verification_status"):
                conflict_notes.append(f"Fact check for '{item.get('claim')}': {item.get('verification_status')} at confidence {item.get('confidence')}.")
            if item.get("calculation_type"):
                valuation_notes.append(f"{item['calculation_type']} result: {item.get('result')} using steps: {', '.join(item.get('steps', []))}.")
        threads = build_investment_threads(observations)
        bullets = self._dedupe(bullets)
        risks = self._dedupe(risks)
        conflict_notes = self._dedupe(conflict_notes)
        return {
            "title": self._title(query, tickers),
            "executive_summary": self._paragraph(bullets[:5]) or "The evidence base is limited; conclusions should be treated as preliminary.",
            "investment_thesis": self._investment_thesis(tickers, financial_rows, risks, sentiment_notes),
            "key_findings": bullets[:10],
            "financial_summary": financial_rows or [{"Metric": "Availability", "Value": "No structured financial rows were returned."}],
            "segment_analysis": segment_notes or ["No segment-level data was available for this request."],
            "management_commentary": management_notes[:6] or ["No earnings transcript observation was available."],
            "risk_assessment": risks[:8] or ["No major explicit risk factor was found in the available observations."],
            "conflict_resolution": conflict_notes or ["No direct data conflict was detected. Structured data and commentary were treated as complementary evidence."],
            "analytical_threads": threads,
            "valuation_and_scenario_notes": valuation_notes or ["No valuation calculation was requested for this query."],
            "recommendations": self._recommendations(tickers, risks, sentiment_notes),
            "confidence_notes": self._confidence_notes(source_register),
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

    @staticmethod
    def _net_cash(financials: dict) -> float | str:
        cash = financials.get("cash_usd_bn")
        debt = financials.get("debt_usd_bn")
        if isinstance(cash, (int, float)) and isinstance(debt, (int, float)):
            return round(cash - debt, 1)
        return "n/a"

    @staticmethod
    def _investment_thesis(tickers: list[str], rows: list[dict], risks: list[str], sentiment_notes: list[str]) -> list[str]:
        if not tickers:
            return ["The research question is thematic, so the thesis is based on cross-company patterns rather than a single security."]
        thesis = [f"The primary coverage target is {', '.join(tickers)}; conclusions are grounded in structured financial rows, official-style risk text, and management/news observations."]
        if rows:
            high_growth = [row["Ticker"] for row in rows if isinstance(row.get("Growth (%)"), (int, float)) and row["Growth (%)"] > 15]
            if high_growth:
                thesis.append(f"Growth appears strongest for {', '.join(high_growth)}, but margin durability and capital intensity still require monitoring.")
        if risks:
            thesis.append("The investment case should be sized against explicit risks rather than headline growth alone.")
        if sentiment_notes:
            thesis.append("Sentiment is used as a market-perception overlay, not as a substitute for reported financial evidence.")
        return thesis

    @staticmethod
    def _recommendations(tickers: list[str], risks: list[str], sentiment_notes: list[str]) -> list[str]:
        target = ", ".join(tickers) if tickers else "the covered theme"
        recs = [
            f"Use {target} as a monitored research candidate, not a final buy/sell call, because this prototype does not ingest live prices.",
            "Verify all numerical figures against live filings and market data before investment use.",
        ]
        if risks:
            recs.append("Create a follow-up checklist for the top disclosed risks and update it after the next filing or earnings call.")
        if sentiment_notes:
            recs.append("Track whether sentiment divergence closes through improved fundamentals or revised market expectations.")
        return recs

    @staticmethod
    def _confidence_notes(source_register: list[str]) -> list[str]:
        unique = sorted(set(source_register))
        notes = [f"Sources used: {', '.join(unique)}."]
        if "sec_edgar_offline_fixture" in unique:
            notes.append("Official filing-style evidence received the highest reliability weight.")
        if "offline_sentiment_model" in unique:
            notes.append("Sentiment evidence is lower confidence and is used mainly to explain market narrative.")
        if any("offline" in source for source in unique):
            notes.append("Offline fixtures make the project reproducible; live APIs should be used for final market decisions.")
        return notes
