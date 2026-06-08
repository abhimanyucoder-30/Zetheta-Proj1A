from synthesis.engine import SynthesisEngine


def test_synthesis_builds_report_sections():
    engine = SynthesisEngine()
    result = engine.synthesize(
        "risk report",
        [{"ticker": "TSLA", "description": "Tesla manufactures EVs.", "risk_factors": ["Pricing pressure"], "source": "sec_edgar_offline_fixture"}],
    )
    assert "executive_summary" in result
    assert "Pricing pressure" in result["risk_assessment"]
