"""Ambiguous query handling."""

from __future__ import annotations

from agent.query_analyzer import QueryAnalysis


def assumptions_for(query: str, analysis: QueryAnalysis) -> list[str]:
    assumptions = []
    if analysis.ambiguity == "high":
        assumptions.append("The query is ambiguous; the agent narrows scope to large US public companies with available structured data.")
    if "banks" in query.lower():
        assumptions.append("For 'the banks', the agent treats JPMorgan as the anchor and discusses diversified US banks rather than regional or global banking systems.")
    if not analysis.tickers:
        assumptions.append("No ticker was explicit, so the agent chooses representative companies based on the query language.")
    return assumptions
