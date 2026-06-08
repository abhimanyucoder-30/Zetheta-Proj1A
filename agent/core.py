"""Hybrid Plan-and-Execute autonomous financial research agent."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from agent.disambiguation import assumptions_for
from agent.error_handler import ErrorHandler
from agent.query_analyzer import QueryAnalysis, analyze_query
from memory.context_manager import ContextManager
from memory.episodic import EpisodicMemory
from memory.vector_store import LocalVectorStore
from synthesis.engine import SynthesisEngine
from tools.tool_registry import ToolRegistry, build_default_registry


@dataclass
class ResearchResult:
    query: str
    plan: list[dict[str, Any]]
    trace: list[dict[str, Any]]
    report: str
    assumptions: list[str]
    degraded_steps: int


@dataclass
class ResearchAgent:
    registry: ToolRegistry | None = None
    memory: LocalVectorStore = field(default_factory=LocalVectorStore)
    context: ContextManager = field(default_factory=ContextManager)
    episodic: EpisodicMemory = field(default_factory=EpisodicMemory)
    synthesizer: SynthesisEngine = field(default_factory=SynthesisEngine)
    errors: ErrorHandler = field(default_factory=ErrorHandler)

    def __post_init__(self) -> None:
        if self.registry is None:
            self.registry = build_default_registry(self.memory)

    def run(self, query: str, simulate_failures: bool = False) -> ResearchResult:
        analysis = analyze_query(query)
        assumptions = assumptions_for(query, analysis)
        plan = self.plan(query, analysis)
        trace: list[dict[str, Any]] = []
        degraded_steps = 0
        for step in plan:
            tool = step["tool"]
            args = dict(step["arguments"])
            if simulate_failures and tool in {"financial_data_api", "sec_filing_search"}:
                args["_force_failure"] = True
            execution = self._execute(tool, args)
            degraded_steps += int(execution.degraded)
            observation = execution.result
            observation["thought"] = step["thought"]
            trace.append(observation)
            self.context.add(observation)
        synthesis = self.synthesizer.synthesize(query, trace)
        sections = {
            "title": synthesis["title"],
            "scope_and_assumptions": assumptions or ["The query was specific enough to proceed without extra assumptions."],
            "executive_summary": synthesis["executive_summary"],
            "investment_thesis": synthesis["investment_thesis"],
            "key_findings": synthesis["key_findings"],
            "financial_summary": synthesis["financial_summary"],
            "segment_analysis": synthesis["segment_analysis"],
            "management_commentary": synthesis["management_commentary"],
            "risk_assessment": synthesis["risk_assessment"],
            "conflict_resolution": synthesis["conflict_resolution"],
            "analytical_threads": synthesis["analytical_threads"],
            "valuation_and_scenario_notes": synthesis["valuation_and_scenario_notes"],
            "recommendations": synthesis["recommendations"],
            "confidence_notes": synthesis["confidence_notes"],
            "data_limitations": self._data_limitations(trace, degraded_steps),
            "methodology": [
                "Hybrid Plan-and-Execute loop.",
                "Authoritative sources weighted above sentiment and web-like snippets.",
                "Numerical claims routed through structured data or explicit calculation where available.",
            ],
        }
        report_result = self.registry.execute("report_generator", {"template": analysis.query_type, "sections": sections, "sources": synthesis["source_register"]})
        report = report_result["report_markdown"]
        self.memory.store(report[:1200], {"ticker": ",".join(analysis.tickers) or "THEME", "source_type": "agent_report"})
        self.episodic.record(query, [step["tool"] for step in plan], trace, ["Memory first for sector queries", "Use SEC-style evidence for risk claims"])
        return ResearchResult(query=query, plan=plan, trace=trace, report=report, assumptions=assumptions, degraded_steps=degraded_steps)

    def plan(self, query: str, analysis: QueryAnalysis) -> list[dict[str, Any]]:
        tickers = analysis.tickers or (["JPM"] if "banks" in query.lower() else ["MSFT"])
        plan: list[dict[str, Any]] = []
        if analysis.query_type == "sector_memory":
            plan.append(self._step("vector_db_search", {"query": query, "top_k": 8}, "Use long-term memory before fresh research."))
            plan.append(self._step("web_search", {"query": "technology sector AI cloud cybersecurity risks", "num_results": 5}, "Supplement memory with current thematic snippets."))
            return plan
        for ticker in tickers:
            plan.append(self._step("company_profile", {"ticker": ticker}, "Establish business model and management context."))
            plan.append(self._step("financial_data_api", {"ticker": ticker, "statement_type": "summary", "period": "annual", "years": 3}, "Pull structured financials for quantitative grounding."))
            if analysis.query_type in {"risk_assessment", "peer_comparison", "full_report", "contradiction_analysis"}:
                plan.append(self._step("sec_filing_search", {"ticker": ticker, "filing_type": "10-K", "year": 2025}, "Anchor risk and segment analysis in official disclosure."))
            if analysis.query_type in {"earnings_analysis", "risk_assessment", "peer_comparison", "full_report", "contradiction_analysis"}:
                plan.append(self._step("earnings_transcript", {"ticker": ticker, "quarter": "Q4", "year": 2025}, "Capture management commentary and Q&A themes."))
            plan.append(self._step("news_sentiment", {"query": ticker, "num_articles": 6, "lookback_days": 45}, "Assess recent market narrative and contradiction risk."))
        if analysis.query_type in {"peer_comparison", "contradiction_analysis", "full_report"}:
            for ticker in tickers[:1]:
                plan.append(self._step("peer_comparison", {"ticker": ticker, "num_peers": 4, "metrics": ["revenue_growth_pct", "operating_margin_pct", "free_cash_flow_usd_bn"]}, "Normalize against relevant peers."))
        if analysis.query_type == "contradiction_analysis":
            plan.append(self._step("fact_checker", {"claim": f"{tickers[0]} shows strong growth but negative news coverage may still be justified.", "sources": ["financial_data_api", "news_sentiment", "sec_filing_search"]}, "Verify the central contradictory claim instead of accepting either side at face value."))
        if analysis.query_type == "full_report":
            plan.append(self._step("calculation_engine", {"calculation_type": "simple_dcf", "inputs": {"free_cash_flow": 27.0, "growth_rate": 0.18, "discount_rate": 0.11, "terminal_growth": 0.03}}, "Add valuation sensitivity with transparent assumptions."))
        return plan

    def _execute(self, tool: str, arguments: dict[str, Any]) -> Any:
        if arguments.pop("_force_failure", False):
            self.errors.breaker.record_failure(tool)
            return self.errors._fallback(self.registry, tool, arguments, RuntimeError("simulated intermittent failure"))
        return self.errors.execute_with_fallback(self.registry, tool, arguments)

    @staticmethod
    def _step(tool: str, arguments: dict[str, Any], thought: str) -> dict[str, Any]:
        return {"tool": tool, "arguments": arguments, "thought": thought}

    @staticmethod
    def _data_limitations(trace: list[dict[str, Any]], degraded_steps: int) -> list[str]:
        notes = [item["degradation_note"] for item in trace if item.get("degradation_note")]
        if not notes:
            return ["No tool failure was recorded during this run."]
        return [f"{degraded_steps} tool step(s) degraded."] + notes
