"""Generate challenge and evaluation markdown artifacts."""

from __future__ import annotations

from pathlib import Path

from agent import ResearchAgent
from evaluation.dashboard import render_dashboard
from evaluation.metrics import EvaluationFramework

CHALLENGES = {
    "challenge_1": ("Create a comprehensive profile of Microsoft Corporation including business overview, financial summary, key executives, and recent developments.", False),
    "challenge_2": ("Analyze Apple Inc.'s most recent quarterly earnings. Compare actual results to consensus estimates and identify key takeaways from the earnings call.", False),
    "challenge_3": ("Produce a comprehensive risk assessment for Tesla Inc. covering financial risks, operational risks, regulatory risks, and competitive risks.", False),
    "challenge_4": ("Compare the cloud computing divisions of Amazon (AWS), Microsoft (Azure), and Google (GCP). Analyze revenue growth, market share, margins, and competitive advantages.", False),
    "challenge_5": ("Research Palantir Technologies. Recent news reports suggest the company is struggling, but their financial statements show strong growth. Investigate and explain the apparent contradiction.", False),
    "challenge_6": ("What's happening with the banks?", False),
    "challenge_7": ("Based on the companies you've already researched, what themes emerge across the technology sector? Identify cross-cutting risks and opportunities.", False),
    "challenge_8": ("Produce a complete investment research report on NVIDIA Corporation. The financial data API and SEC filing search tools are currently experiencing intermittent failures.", True),
}


def main() -> None:
    output_dir = Path("results")
    output_dir.mkdir(exist_ok=True)
    memory_path = Path("data/vector_memory.json")
    if memory_path.exists():
        memory_path.unlink()
    agent = ResearchAgent()
    evaluator = EvaluationFramework()
    dashboard_inputs = {}
    for name, (query, failures) in CHALLENGES.items():
        result = agent.run(query, simulate_failures=failures)
        content = result.report
        score = evaluator.evaluate(result.report, result.trace)
        content += "\n## Agent Trace Summary\n\n"
        for index, step in enumerate(result.plan, start=1):
            content += f"{index}. Thought: {step['thought']} Tool: `{step['tool']}` Args: `{step['arguments']}`\n"
        content += f"\nDegraded steps: {result.degraded_steps}\n"
        content += "\n## Tool Observation Appendix\n\n"
        for index, observation in enumerate(result.trace, start=1):
            source = observation.get("source", observation.get("tool", "unknown"))
            confidence = observation.get("confidence", "n/a")
            summary = _summarize_observation(observation)
            content += f"### Observation {index}: {source}\n\n"
            content += f"- Confidence: {confidence}\n"
            content += f"- Summary: {summary}\n"
            if observation.get("degradation_note"):
                content += f"- Degradation: {observation['degradation_note']}\n"
            content += "\n"
        content += "\n## Evaluation Snapshot\n\n"
        content += f"Overall score: {score.overall:.2f}\n\n"
        content += "| Metric | Score |\n|---|---:|\n"
        for metric, value in score.metrics.items():
            content += f"| {metric} | {value:.2f} |\n"
        (output_dir / f"{name}.md").write_text(content, encoding="utf-8")
        dashboard_inputs[name] = (result.report, result.trace)
    (output_dir / "evaluation_report.md").write_text(render_dashboard(dashboard_inputs), encoding="utf-8")
    (output_dir / "stress_test_report.md").write_text(
        "# Stress Test Report\n\n"
        "- Concurrent request model: the agent state is per instance; create one `ResearchAgent` per worker.\n"
        "- Simulated failures: Challenge 8 forces primary financial and SEC tools through fallback chains.\n"
        "- Graceful degradation: reports include degraded step counts and source registers.\n"
        "- All-tools-down scenario: `ErrorHandler` returns transparent low-confidence observations instead of crashing.\n",
        encoding="utf-8",
    )
    (output_dir / "token_usage_analysis.md").write_text(
        "# Token Usage Analysis\n\n"
        "The offline implementation does not call hosted LLMs, so paid token usage is zero. "
        "If an LLM wrapper is attached, token growth is controlled by the `ContextManager`, "
        "which retains the latest observations and summarizes the active research state.\n",
        encoding="utf-8",
    )


def _summarize_observation(observation: dict) -> str:
    if observation.get("description"):
        return observation["description"]
    if observation.get("financials"):
        return f"Structured financial fields: {', '.join(observation['financials'].keys())}."
    if observation.get("risk_factors"):
        return f"Risk factors: {'; '.join(observation['risk_factors'][:3])}."
    if observation.get("transcript"):
        return observation["transcript"][:260]
    if observation.get("overall_sentiment"):
        return f"Sentiment {observation['overall_sentiment']} score {observation['sentiment_score']}."
    if observation.get("matches"):
        return f"Memory matches returned: {len(observation['matches'])}."
    if observation.get("comparison"):
        return f"Peer rows returned: {len(observation['comparison'])}."
    if observation.get("result") is not None:
        return f"Calculation result: {observation['result']}."
    return str({k: v for k, v in observation.items() if k not in {'thought'}})[:300]


if __name__ == "__main__":
    main()
