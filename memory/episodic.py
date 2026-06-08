"""Episodic memory for strategies and failure patterns."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class Episode:
    query: str
    plan: list[str]
    tools_used: list[str]
    quality_notes: list[str]


@dataclass
class EpisodicMemory:
    episodes: list[Episode] = field(default_factory=list)

    def record(self, query: str, plan: list[str], trace: list[dict[str, Any]], quality_notes: list[str] | None = None) -> None:
        self.episodes.append(Episode(query=query, plan=plan, tools_used=[step["tool"] for step in trace if "tool" in step], quality_notes=quality_notes or []))

    def strategies_for(self, query: str) -> list[str]:
        query_l = query.lower()
        strategies: list[str] = []
        for episode in self.episodes:
            if any(word in episode.query.lower() for word in query_l.split()):
                strategies.extend(episode.quality_notes)
        return strategies[-5:]
