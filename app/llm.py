"""LLM access through the LiteLLM proxy: model factory, rate limiting, retries, spend tracking, budgets.

- Rate limit: a process-wide limiter (LLM_RPM, default 8/min, under the proxy's 10/min) is applied to
  every HTTP request, including SDK retries.
- Retries: the OpenAI SDK retries 429/5xx up to LLM_MAX_RETRIES times with backoff, honouring Retry-After.
- Spend: the proxy reports each call's cost in the `x-litellm-response-cost` header; it is recorded per
  session and checked against per-session and total budgets before every request.
- Cost: prompt caching (LiteLLM cache_control injection) and a cheaper model when the budget runs low.
"""

from __future__ import annotations

import contextvars
import logging
import threading
import time
from dataclasses import dataclass, field
from typing import Any, Callable

import httpx
from aiolimiter import AsyncLimiter
from openai import AsyncOpenAI
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.providers.litellm import LiteLLMProvider
from pydantic_ai.settings import ModelSettings

from app.config import Settings

log = logging.getLogger("llm")


class BudgetExceeded(Exception):
    pass


@dataclass
class TurnMeter:
    """Per-turn context: which session is spending, and where to report progress."""

    session_id: str
    turn_id: str
    model: str
    emit: Callable[[dict[str, Any]], None] | None = None
    calls: int = 0
    cost_usd: float = 0.0
    usage: list[dict[str, Any]] = field(default_factory=list)


current_turn: contextvars.ContextVar[TurnMeter | None] = contextvars.ContextVar("current_turn", default=None)


class SpendLedger:
    """Tracks spend in this process plus a starting figure read from the proxy (/key/info)."""

    def __init__(self, settings: Settings, record: Callable[[TurnMeter, dict[str, Any]], None] | None = None,
                 session_spend: Callable[[str], float] | None = None) -> None:
        self.settings = settings
        self.record = record
        self.session_spend = session_spend
        self.key_spend_at_start: float | None = None
        self.spent_since_start = 0.0
        self._lock = threading.Lock()

    async def refresh_key_spend(self) -> float | None:
        try:
            async with httpx.AsyncClient(timeout=10) as c:
                r = await c.get(f"{self.settings.llm_base_url.rstrip('/')}/key/info",
                                headers={"Authorization": f"Bearer {self.settings.llm_api_key}"})
                r.raise_for_status()
                info = r.json().get("info", {})
                with self._lock:
                    self.key_spend_at_start = float(info.get("spend") or 0.0)
                    self.spent_since_start = 0.0
                return self.key_spend_at_start
        except Exception as exc:  # the guard still works from local accounting
            log.warning("could not read key spend: %s", exc)
            return None

    @property
    def spent_total(self) -> float:
        return (self.key_spend_at_start or 0.0) + self.spent_since_start

    def remaining(self) -> float:
        return self.settings.budget_total_usd - self.settings.budget_reserve_usd - self.spent_total

    def check(self, meter: TurnMeter | None) -> None:
        if self.remaining() <= 0:
            raise BudgetExceeded(
                f"LLM budget reserve reached (spent ${self.spent_total:.2f} of ${self.settings.budget_total_usd:.2f}).")
        if meter and self.session_spend:
            s = self.session_spend(meter.session_id)  # includes this turn's calls (recorded per call)
            if s >= self.settings.budget_session_usd:
                raise BudgetExceeded(f"This session reached its ${self.settings.budget_session_usd:.2f} budget.")

    def add(self, meter: TurnMeter | None, cost: float, usage: dict[str, Any]) -> None:
        with self._lock:
            self.spent_since_start += cost
        if meter:
            meter.calls += 1
            meter.cost_usd += cost
            meter.usage.append(usage)
            if self.record:
                self.record(meter, usage)


class LLMClient:
    """Builds models that share one rate limiter, one HTTP client and one spend ledger."""

    def __init__(self, settings: Settings, spend: SpendLedger,
                 transport: httpx.AsyncBaseTransport | None = None) -> None:
        self.settings = settings
        self.spend = spend
        self.limiter = AsyncLimiter(max(1, settings.llm_rpm), 60)
        self.http = httpx.AsyncClient(
            transport=transport,
            timeout=httpx.Timeout(settings.llm_timeout_s, connect=15),
            event_hooks={"request": [self._before], "response": [self._after]},
        )
        self.openai = AsyncOpenAI(
            base_url=settings.llm_base_url.rstrip("/"), api_key=settings.llm_api_key or "missing",
            max_retries=settings.llm_max_retries, http_client=self.http,
        )
        self.provider = LiteLLMProvider(openai_client=self.openai)
        self._models: dict[str, OpenAIChatModel] = {}

    async def _before(self, request: httpx.Request) -> None:
        if not request.url.path.endswith("/chat/completions"):
            return
        meter = current_turn.get()
        # Budget is checked by the runner before each model step (raising here would be retried by the SDK).
        if not self.limiter.has_capacity() and meter and meter.emit:
            meter.emit({"type": "status", "message": "Waiting for the LLM rate limit (10 calls/min)…"})
        await self.limiter.acquire()
        request.extensions["t0"] = time.monotonic()

    async def _after(self, response: httpx.Response) -> None:
        if not response.request.url.path.endswith("/chat/completions"):
            return
        meter = current_turn.get()
        if response.status_code == 429 and meter and meter.emit:
            meter.emit({"type": "status", "message": "Rate limited by the proxy; backing off and retrying…"})
        cost_hdr = response.headers.get("x-litellm-response-cost")
        try:
            cost = float(cost_hdr) if cost_hdr else 0.0
        except ValueError:
            cost = 0.0
        usage = {"status": response.status_code, "cost_usd": cost,
                 "model": response.headers.get("x-litellm-model-group") or (meter.model if meter else ""),
                 "latency_s": round(time.monotonic() - response.request.extensions.get("t0", time.monotonic()), 2)}
        self.spend.add(meter, cost, usage)

    def model_name_for_turn(self) -> str:
        if self.spend.remaining() < self.settings.budget_fast_below_usd:
            return self.settings.llm_model_fast
        return self.settings.llm_model

    def model(self, name: str) -> OpenAIChatModel:
        if name not in self._models:
            self._models[name] = OpenAIChatModel(name, provider=self.provider)
        return self._models[name]

    def model_settings(self, name: str) -> ModelSettings:
        s: dict[str, Any] = {
            "max_tokens": self.settings.llm_max_tokens,
            "parallel_tool_calls": True,
            "timeout": self.settings.llm_timeout_s,
        }
        if self.settings.llm_thinking and self.settings.llm_thinking != "off":
            s["thinking"] = self.settings.llm_thinking
        if self.settings.llm_prompt_cache and name.startswith("claude"):
            # LiteLLM adds Anthropic cache_control markers: system prompt (with tools before it) and the
            # latest message, so each step of a turn and every follow-up reads the shared prefix from cache.
            s["extra_body"] = {"cache_control_injection_points": [
                {"location": "message", "role": "system"}, {"location": "message", "index": -1}]}
        return ModelSettings(**s)

    async def aclose(self) -> None:
        await self.http.aclose()
