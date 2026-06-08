from tools.tool_registry import ToolValidationError, build_default_registry


def test_registry_has_minimum_required_tools():
    registry = build_default_registry()
    assert len(registry.names()) >= 10
    assert "sec_filing_search" in registry.names()
    assert "calculation_engine" in registry.names()


def test_company_profile_tool_returns_structured_data():
    registry = build_default_registry()
    result = registry.execute("company_profile", {"ticker": "MSFT"})
    assert result["ticker"] == "MSFT"
    assert result["executives"]


def test_validation_rejects_bad_enum():
    registry = build_default_registry()
    try:
        registry.execute("financial_data_api", {"ticker": "MSFT", "period": "monthly"})
    except ToolValidationError:
        assert True
    else:
        raise AssertionError("Expected ToolValidationError")


def test_calculation_engine_growth():
    registry = build_default_registry()
    result = registry.execute("calculation_engine", {"calculation_type": "growth_rate", "inputs": {"prior": 100, "current": 125}})
    assert result["result"] == 25
