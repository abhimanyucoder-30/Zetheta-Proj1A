"""Tool registry with schema validation and dispatch.

The registry intentionally uses the OpenAI-style tool schema shape so it can be
plugged into a hosted LLM later. In offline mode it dispatches to local Python
functions that return structured, source-tagged observations.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable


class ToolValidationError(ValueError):
    """Raised when a tool call misses required parameters or bad enum values."""


@dataclass(frozen=True)
class Tool:
    name: str
    description: str
    parameters: dict[str, Any]
    handler: Callable[..., dict[str, Any]]
    fallbacks: tuple[str, ...] = ()

    def schema(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "description": self.description,
            "parameters": self.parameters,
        }


class ToolRegistry:
    """Central catalog and execution layer for agent tools."""

    def __init__(self) -> None:
        self._tools: dict[str, Tool] = {}

    def register(self, tool: Tool) -> None:
        if tool.name in self._tools:
            raise ValueError(f"Tool already registered: {tool.name}")
        self._tools[tool.name] = tool

    def get(self, name: str) -> Tool:
        try:
            return self._tools[name]
        except KeyError as exc:
            raise KeyError(f"Unknown tool: {name}") from exc

    def schemas(self) -> list[dict[str, Any]]:
        return [tool.schema() for tool in self._tools.values()]

    def names(self) -> list[str]:
        return sorted(self._tools)

    def execute(self, name: str, arguments: dict[str, Any]) -> dict[str, Any]:
        tool = self.get(name)
        self._validate(tool, arguments)
        result = tool.handler(**arguments)
        result.setdefault("tool", name)
        result.setdefault("source", name)
        result.setdefault("confidence", 0.7)
        return result

    def _validate(self, tool: Tool, arguments: dict[str, Any]) -> None:
        params = tool.parameters
        required = params.get("required", [])
        missing = [key for key in required if key not in arguments]
        if missing:
            raise ToolValidationError(f"{tool.name} missing required parameters: {missing}")
        properties = params.get("properties", {})
        for key, value in arguments.items():
            spec = properties.get(key)
            if not spec:
                continue
            if "enum" in spec and value not in spec["enum"]:
                raise ToolValidationError(f"{tool.name}.{key} must be one of {spec['enum']}")


def _object_schema(properties: dict[str, Any], required: list[str]) -> dict[str, Any]:
    return {"type": "object", "properties": properties, "required": required}


def build_default_registry(memory_store: Any | None = None) -> ToolRegistry:
    from tools.calculator import calculation_engine
    from tools.company_profile import company_profile
    from tools.earnings import earnings_transcript
    from tools.fact_checker import fact_checker
    from tools.financial_api import financial_data_api
    from tools.news_sentiment import news_sentiment
    from tools.peer_comparison import peer_comparison
    from tools.report_gen import report_generator
    from tools.sec_edgar import sec_filing_search
    from tools.web_search import web_search

    registry = ToolRegistry()
    registry.register(
        Tool(
            "sec_filing_search",
            "Retrieve SEC-style filing excerpts for a public company. Use for official risk factors, segment disclosures, and management discussion.",
            _object_schema(
                {
                    "ticker": {"type": "string"},
                    "filing_type": {"type": "string", "enum": ["10-K", "10-Q", "8-K", "DEF 14A"]},
                    "year": {"type": "integer"},
                },
                ["ticker", "filing_type"],
            ),
            sec_filing_search,
            ("web_search", "company_profile"),
        )
    )
    registry.register(
        Tool(
            "web_search",
            "Search current web-like research snippets for news, strategy, regulation, and market commentary.",
            _object_schema(
                {
                    "query": {"type": "string"},
                    "num_results": {"type": "integer"},
                    "date_range": {"type": "string"},
                },
                ["query"],
            ),
            web_search,
            ("news_sentiment", "vector_db_search"),
        )
    )
    registry.register(
        Tool(
            "earnings_transcript",
            "Retrieve a compact earnings call transcript summary with management tone, Q&A themes, and guidance notes.",
            _object_schema(
                {"ticker": {"type": "string"}, "quarter": {"type": "string"}, "year": {"type": "integer"}},
                ["ticker"],
            ),
            earnings_transcript,
            ("web_search", "financial_data_api"),
        )
    )
    registry.register(
        Tool(
            "financial_data_api",
            "Retrieve structured financial statement data and ratios for a ticker.",
            _object_schema(
                {
                    "ticker": {"type": "string"},
                    "statement_type": {"type": "string"},
                    "period": {"type": "string", "enum": ["annual", "quarterly"]},
                    "years": {"type": "integer"},
                },
                ["ticker"],
            ),
            financial_data_api,
            ("company_profile", "calculation_engine"),
        )
    )
    registry.register(
        Tool(
            "news_sentiment",
            "Summarize recent news tone and identify positive, negative, and mixed themes.",
            _object_schema(
                {"query": {"type": "string"}, "num_articles": {"type": "integer"}, "lookback_days": {"type": "integer"}},
                ["query"],
            ),
            news_sentiment,
            ("web_search",),
        )
    )

    def vector_db_search(query: str, top_k: int = 5, filter: dict[str, Any] | None = None) -> dict[str, Any]:
        if memory_store is None:
            return {"matches": [], "summary": "No vector store attached.", "confidence": 0.2}
        return memory_store.search(query, top_k=top_k, metadata_filter=filter)

    def vector_db_store(content: str, metadata: dict[str, Any]) -> dict[str, Any]:
        if memory_store is None:
            return {"stored": False, "document_id": None, "confidence": 0.2}
        return memory_store.store(content, metadata)

    registry.register(
        Tool(
            "vector_db_search",
            "Search long-term semantic memory for previous findings before making new external calls.",
            _object_schema({"query": {"type": "string"}, "top_k": {"type": "integer"}, "filter": {"type": "object"}}, ["query"]),
            vector_db_search,
            ("web_search",),
        )
    )
    registry.register(
        Tool(
            "vector_db_store",
            "Store a research finding in long-term memory with ticker, date, and source metadata.",
            _object_schema({"content": {"type": "string"}, "metadata": {"type": "object"}}, ["content", "metadata"]),
            vector_db_store,
        )
    )
    registry.register(
        Tool(
            "company_profile",
            "Retrieve company overview, sector, executives, business description, and recent developments.",
            _object_schema({"ticker": {"type": "string"}}, ["ticker"]),
            company_profile,
            ("web_search",),
        )
    )
    registry.register(
        Tool(
            "peer_comparison",
            "Identify peers and compare selected financial or operating metrics.",
            _object_schema(
                {"ticker": {"type": "string"}, "num_peers": {"type": "integer"}, "metrics": {"type": "array"}},
                ["ticker"],
            ),
            peer_comparison,
            ("financial_data_api",),
        )
    )
    registry.register(
        Tool(
            "report_generator",
            "Format synthesized research into a markdown investment research report.",
            _object_schema({"template": {"type": "string"}, "sections": {"type": "object"}, "sources": {"type": "array"}}, ["template", "sections"]),
            report_generator,
        )
    )
    registry.register(
        Tool(
            "fact_checker",
            "Cross-check a claim against retrieved evidence and return support status with confidence.",
            _object_schema({"claim": {"type": "string"}, "sources": {"type": "array"}}, ["claim"]),
            fact_checker,
            ("web_search", "sec_filing_search"),
        )
    )
    registry.register(
        Tool(
            "calculation_engine",
            "Run financial calculations such as margins, growth rates, ratios, and simplified DCF scenarios.",
            _object_schema({"calculation_type": {"type": "string"}, "inputs": {"type": "object"}}, ["calculation_type", "inputs"]),
            calculation_engine,
        )
    )
    return registry
