"""Short-term context management."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class ContextManager:
    max_observations: int = 16
    observations: list[dict[str, Any]] = field(default_factory=list)

    def add(self, observation: dict[str, Any]) -> None:
        self.observations.append(observation)
        if len(self.observations) > self.max_observations:
            self.observations = self.observations[-self.max_observations :]

    def summary(self) -> str:
        parts = []
        for item in self.observations[-8:]:
            tool = item.get("tool") or item.get("source", "observation")
            if "summary" in item:
                text = item["summary"]
            elif "name" in item:
                text = f"{item.get('ticker')}: {item.get('name')}"
            elif "financials" in item:
                text = f"{item.get('ticker')} financials retrieved"
            else:
                text = str(item)[:180]
            parts.append(f"{tool}: {text}")
        return "\n".join(parts)
