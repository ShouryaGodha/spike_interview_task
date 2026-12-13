"""Runtime configuration. Everything comes from environment variables (or a local .env file)."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # Data
    fixtures_dir: Path = Path("./fixtures")

    # LLM access (LiteLLM proxy, OpenAI-compatible)
    llm_base_url: str = "https://litellm.internal.getspike.co"
    llm_api_key: str = ""
    llm_model: str = "claude-sonnet-5-5"
    llm_model_fast: str = "claude-haiku-5-5"
    llm_thinking: str = "low"  # reasoning effort: minimal|low|medium|high, or "off"
    llm_max_tokens: int = 6000
    llm_timeout_s: float = 120.0
    llm_max_retries: int = 3  # SDK retries on 429/5xx, honouring Retry-After
    llm_rpm: int = 8  # client-side cap, below the proxy's 10 requests/minute
    llm_prompt_cache: bool = True

    # Budget guards (USD). Spend is measured from the proxy's per-call cost header.
    budget_total_usd: float = 20.0  # what the key allows
    budget_reserve_usd: float = 1.0  # never spend the last dollar
    budget_session_usd: float = 1.50  # per chat session
    budget_fast_below_usd: float = 3.0  # below this remaining budget, use the fast model

    # Per-turn agent limits
    max_model_requests_per_turn: int = 12
    max_tool_calls_per_turn: int = 24

    # Storage
    db_path: Path = Path("./data/app.db")
    drafts_dir: Path = Path("./drafts")
    audit_log: Path = Path("./data/audit.log")

    # Web search (public context)
    web_search_enabled: bool = True
    web_search_max_results: int = 5

    # Sandbox limits for agent-written SQL
    sql_timeout_s: float = 5.0
    sql_max_rows: int = 200


@lru_cache
def get_settings() -> Settings:
    return Settings()
