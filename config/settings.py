"""Environment-backed settings for optional live integrations."""

from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    mode: str = os.getenv("ARA1_MODE", "offline")
    sec_user_agent: str = os.getenv("SEC_USER_AGENT", "ARA-1 student project contact@example.com")
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    anthropic_api_key: str = os.getenv("ANTHROPIC_API_KEY", "")
    tavily_api_key: str = os.getenv("TAVILY_API_KEY", "")
    alpha_vantage_api_key: str = os.getenv("ALPHA_VANTAGE_API_KEY", "")
    fmp_api_key: str = os.getenv("FMP_API_KEY", "")


settings = Settings()
