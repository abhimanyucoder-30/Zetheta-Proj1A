"""Parser utilities for future LLM integration."""

from __future__ import annotations

import json
from typing import Any


def parse_tool_call(text: str) -> dict[str, Any]:
    """Parse a JSON tool call emitted by an LLM-like planner."""
    return json.loads(text)
