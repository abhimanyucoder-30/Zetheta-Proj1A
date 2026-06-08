"""Error handling and graceful degradation."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from agent.circuit_breaker import CircuitBreaker
from agent.fallback_chains import FALLBACK_CHAINS


@dataclass
class ToolExecutionResult:
    result: dict[str, Any]
    degraded: bool = False


class ErrorHandler:
    def __init__(self, breaker: CircuitBreaker | None = None) -> None:
        self.breaker = breaker or CircuitBreaker()

    def execute_with_fallback(self, registry: Any, tool_name: str, arguments: dict[str, Any]) -> ToolExecutionResult:
        if not self.breaker.allow(tool_name):
            return self._fallback(registry, tool_name, arguments, RuntimeError("circuit open"))
        try:
            result = registry.execute(tool_name, arguments)
            self.breaker.record_success(tool_name)
            return ToolExecutionResult(result=result)
        except Exception as exc:  # noqa: BLE001 - tool boundary must degrade gracefully
            self.breaker.record_failure(tool_name)
            return self._fallback(registry, tool_name, arguments, exc)

    def _fallback(self, registry: Any, tool_name: str, arguments: dict[str, Any], exc: Exception) -> ToolExecutionResult:
        for fallback in FALLBACK_CHAINS.get(tool_name, []):
            try:
                mapped = self._map_args(fallback, arguments)
                result = registry.execute(fallback, mapped)
                result["degradation_note"] = f"{tool_name} failed: {exc}. Used fallback {fallback}."
                return ToolExecutionResult(result=result, degraded=True)
            except Exception:
                continue
        return ToolExecutionResult(
            result={
                "tool": tool_name,
                "error": str(exc),
                "degradation_note": f"{tool_name} unavailable and no fallback succeeded.",
                "confidence": 0.1,
            },
            degraded=True,
        )

    @staticmethod
    def _map_args(tool_name: str, original: dict[str, Any]) -> dict[str, Any]:
        ticker = original.get("ticker", "")
        if tool_name == "web_search":
            return {"query": ticker or str(original), "num_results": 5}
        if tool_name == "company_profile":
            return {"ticker": ticker}
        if tool_name == "news_sentiment":
            return {"query": ticker or str(original)}
        if tool_name == "vector_db_search":
            return {"query": ticker or str(original), "top_k": 5}
        if tool_name == "financial_data_api":
            return {"ticker": ticker}
        return original
