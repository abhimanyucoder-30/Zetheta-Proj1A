"""Circuit breaker for unreliable tools."""

from __future__ import annotations

from collections import defaultdict


class CircuitBreaker:
    def __init__(self, failure_threshold: int = 3) -> None:
        self.failure_threshold = failure_threshold
        self.failures: dict[str, int] = defaultdict(int)

    def allow(self, tool_name: str) -> bool:
        return self.failures[tool_name] < self.failure_threshold

    def record_success(self, tool_name: str) -> None:
        self.failures[tool_name] = 0

    def record_failure(self, tool_name: str) -> None:
        self.failures[tool_name] += 1
