from agent import ResearchAgent
from agent.query_analyzer import analyze_query


def test_agent_runs_company_profile():
    agent = ResearchAgent()
    result = agent.run("Create a comprehensive profile of Microsoft Corporation")
    assert "Microsoft" in result.report
    assert result.trace


def test_agent_handles_ambiguous_banks_query():
    agent = ResearchAgent()
    result = agent.run("What's happening with the banks?")
    assert "ambiguous" in result.report.lower()
    assert result.assumptions


def test_agent_degrades_under_simulated_failures():
    agent = ResearchAgent()
    result = agent.run("Produce a complete investment research report on NVIDIA Corporation", simulate_failures=True)
    assert result.degraded_steps >= 1
    assert "NVIDIA" in result.report


def test_query_analyzer_ignores_finance_acronyms():
    analysis = analyze_query("Produce a complete investment research report on NVIDIA Corporation. The financial data API and SEC tools are failing.")
    assert analysis.tickers == ["NVDA"]


def test_contradiction_query_uses_fact_checker():
    agent = ResearchAgent()
    result = agent.run("Research Palantir Technologies. Recent news reports suggest the company is struggling, but their financial statements show strong growth. Investigate and explain the apparent contradiction.")
    planned_tools = [step["tool"] for step in result.plan]
    assert "fact_checker" in planned_tools
    assert "PLTR" in result.report
