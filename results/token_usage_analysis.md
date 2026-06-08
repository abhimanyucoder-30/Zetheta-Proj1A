# Token Usage Analysis

The offline implementation does not call hosted LLMs, so paid token usage is zero. If an LLM wrapper is attached, token growth is controlled by the `ContextManager`, which retains the latest observations and summarizes the active research state.
