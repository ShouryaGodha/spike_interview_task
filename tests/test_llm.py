"""Rate limiting, 429 backoff, spend tracking and budget guards (mock transport, no network)."""

from __future__ import annotations

import json

import httpx
import pytest

from app.llm import BudgetExceeded, LLMClient, SpendLedger, TurnMeter, current_turn

COMPLETION = {
    "id": "x", "object": "chat.completion", "created": 0, "model": "m",
    "choices": [{"index": 0, "finish_reason": "stop", "message": {"role": "assistant", "content": "ok"}}],
    "usage": {"prompt_tokens": 10, "completion_tokens": 2, "total_tokens": 12},
}


def make_client(settings, handler, recorded):
    spend = SpendLedger(settings, record=lambda m, u: recorded.append(u), session_spend=lambda s: 0.0)
    spend.key_spend_at_start = 0.0
    return LLMClient(settings, spend, transport=httpx.MockTransport(handler))


async def test_429_is_retried_with_backoff_and_cost_is_recorded(settings):
    settings.llm_max_retries = 2
    calls = []

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(request)
        if len(calls) == 1:
            return httpx.Response(429, headers={"retry-after": "0"}, json={"error": {"message": "rate limited"}})
        return httpx.Response(200, headers={"x-litellm-response-cost": "0.0123"}, json=COMPLETION)

    recorded: list = []
    llm = make_client(settings, handler, recorded)
    meter = TurnMeter("s", "t", "m")
    current_turn.set(meter)
    r = await llm.openai.chat.completions.create(model="m", messages=[{"role": "user", "content": "hi"}])
    assert r.choices[0].message.content == "ok"
    assert len(calls) == 2, "one retry after the 429"
    assert [u["status"] for u in recorded] == [429, 200]
    assert meter.cost_usd == pytest.approx(0.0123) and llm.spend.spent_since_start == pytest.approx(0.0123)
    await llm.aclose()


async def test_limiter_is_shared_and_counts_every_request(settings):
    settings.llm_rpm = 2
    llm = make_client(settings, lambda r: httpx.Response(200, json=COMPLETION), [])
    for _ in range(2):
        await llm.openai.chat.completions.create(model="m", messages=[{"role": "user", "content": "hi"}])
    assert not llm.limiter.has_capacity(), "a third call this minute would wait"
    await llm.aclose()


def test_budget_guards(settings):
    settings.budget_total_usd, settings.budget_reserve_usd = 5.0, 1.0
    spend = SpendLedger(settings, session_spend=lambda s: 2.0)
    spend.key_spend_at_start = 4.5
    with pytest.raises(BudgetExceeded, match="reserve"):
        spend.check(None)
    spend.key_spend_at_start = 0.0
    settings.budget_session_usd = 1.5
    with pytest.raises(BudgetExceeded, match="session"):
        spend.check(TurnMeter("s", "t", "m"))


def test_fast_model_when_budget_runs_low(settings):
    settings.budget_total_usd, settings.budget_reserve_usd, settings.budget_fast_below_usd = 20, 1, 3
    llm = LLMClient(settings, SpendLedger(settings))
    llm.spend.key_spend_at_start = 10.0
    assert llm.model_name_for_turn() == settings.llm_model
    llm.spend.key_spend_at_start = 16.5
    assert llm.model_name_for_turn() == settings.llm_model_fast


def test_prompt_caching_and_no_sampling_params(settings):
    llm = LLMClient(settings, SpendLedger(settings))
    s = llm.model_settings("claude-sonnet-5-5")
    assert s["extra_body"]["cache_control_injection_points"][0] == {"location": "message", "role": "system"}
    assert "temperature" not in s and "tool_choice" not in s
    assert "extra_body" not in llm.model_settings("gpt-5-mini")
    json.dumps(s)
