from agent import ResearchAgent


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
