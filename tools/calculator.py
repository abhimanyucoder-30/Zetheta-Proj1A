"""Financial calculation engine."""

from __future__ import annotations


def calculation_engine(calculation_type: str, inputs: dict) -> dict:
    ctype = calculation_type.lower()
    steps: list[str] = []
    if ctype in {"margin", "operating_margin"}:
        result = (inputs["operating_income"] / inputs["revenue"]) * 100
        steps.append("operating_income / revenue * 100")
    elif ctype in {"growth", "growth_rate"}:
        result = ((inputs["current"] - inputs["prior"]) / abs(inputs["prior"])) * 100
        steps.append("(current - prior) / abs(prior) * 100")
    elif ctype == "net_cash":
        result = inputs.get("cash", 0) - inputs.get("debt", 0)
        steps.append("cash - debt")
    elif ctype == "simple_dcf":
        fcf = inputs["free_cash_flow"]
        growth = inputs.get("growth_rate", 0.05)
        discount = inputs.get("discount_rate", 0.1)
        terminal = inputs.get("terminal_growth", 0.025)
        cash_flows = [fcf * ((1 + growth) ** year) for year in range(1, 6)]
        pv = sum(cf / ((1 + discount) ** i) for i, cf in enumerate(cash_flows, start=1))
        terminal_value = cash_flows[-1] * (1 + terminal) / (discount - terminal)
        result = pv + terminal_value / ((1 + discount) ** 5)
        steps.extend(["project five years of FCF", "discount explicit cash flows", "apply Gordon growth terminal value"])
    else:
        result = None
        steps.append(f"unsupported calculation type: {calculation_type}")
    return {"calculation_type": calculation_type, "result": result, "steps": steps, "source": "calculation_engine", "confidence": 0.88 if result is not None else 0.25}
