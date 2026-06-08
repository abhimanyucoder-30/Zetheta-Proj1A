# Optimization Log

## Prompt and Planning

The initial planner used only profile and sentiment tools for many queries. It was adjusted to include SEC-style evidence for risk, comparison, and full-report tasks.

## Synthesis

The first synthesis pass underused financial metrics. It was updated to surface revenue, growth, operating margin, free cash flow, and segment mix directly in key findings.

## Memory

The vector memory is lightweight but persistent. It is optimized for inspectability over retrieval sophistication, which is suitable for offline review. A production version should replace token-overlap search with embeddings.

## Error Handling

The fallback layer was centralized so every tool can degrade consistently. Circuit breaker state prevents repeated calls to a failing primary tool.
