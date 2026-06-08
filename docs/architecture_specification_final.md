# Architecture Specification: ARA-1

## Design Choice

ARA-1 uses a hybrid Plan-and-Execute architecture. The agent first classifies a research query, chooses tickers and research depth, builds a plan, executes tools, stores useful findings, and synthesizes a sourced markdown report.

This choice is more auditable than a pure ReAct loop because the plan is visible before execution. The implementation still preserves ReAct-style traces by recording the thought behind each tool call and the observation returned by each tool.

## Cognitive Loop

1. Query analysis classifies the request as company profile, earnings analysis, risk assessment, peer comparison, sector-memory analysis, or full report.
2. Disambiguation records assumptions for vague requests.
3. Planning selects tools based on the query type and target tickers.
4. Execution routes each action through the registry and error handler.
5. Memory stores final report excerpts and retrieves prior notes for sector-level work.
6. Synthesis combines observations using a reliability hierarchy.
7. Report generation creates a structured markdown output with source register.

## Memory Architecture

Short-term memory is handled by `ContextManager`, which keeps the latest observations and can summarize them for future LLM prompts. Long-term memory is handled by `LocalVectorStore`, a lightweight semantic-search stand-in that persists to `data/vector_memory.json`. Episodic memory stores strategies and tool histories from prior runs.

## Source Reliability

The source hierarchy places official filing-style data first, structured financial data second, company profile data third, earnings commentary fourth, and news/sentiment after that. This mirrors financial research practice: market commentary can explain perception, but it should not override reported numbers without evidence.

## Error Handling

Every tool call goes through `ErrorHandler`. If a tool fails or its circuit breaker opens, fallback chains attempt adjacent tools. If all fallbacks fail, the agent returns a transparent low-confidence observation rather than crashing or fabricating.

## Extensibility

The offline handlers can be replaced with live integrations while preserving the same schema:

- SEC EDGAR for `sec_filing_search`
- FMP or Alpha Vantage for `financial_data_api`
- Tavily or SerpAPI for `web_search`
- FMP transcript endpoint for `earnings_transcript`
- Chroma, Qdrant, Pinecone, or Weaviate for `vector_db_search` and `vector_db_store`

## Evaluation

`EvaluationFramework` scores 22 dimensions including numerical grounding, source diversity, memory utilization, conflict resolution, hallucination control, degradation transparency, trace auditability, and reproducibility.
