"""End-to-end chat flows with a scripted model (no LLM spend): verification retry, follow-up reuse,
restart durability, redirect mid-task, cross-client refusal, SSE endpoint, other data directory."""

from __future__ import annotations

import asyncio
import json
import re
from typing import Any

import pytest
from fastapi.testclient import TestClient
from pydantic_ai.messages import ModelMessage, ModelRequest, ModelResponse, ToolCallPart, ToolReturnPart, UserPromptPart
from pydantic_ai.models.function import AgentInfo, FunctionModel

from app.llm import LLMClient
from app.main import build_service
from tests.conftest import CANARY


# ---- scripted model helpers ---------------------------------------------------------------------
def last_user_prompt(messages: list[ModelMessage]) -> str:
    for m in reversed(messages):
        if isinstance(m, ModelRequest):
            for p in m.parts:
                if isinstance(p, UserPromptPart):
                    return str(p.content)
    return ""


def since_last_prompt(messages: list[ModelMessage]) -> list[ModelMessage]:
    for i in range(len(messages) - 1, -1, -1):
        m = messages[i]
        if isinstance(m, ModelRequest) and any(isinstance(p, UserPromptPart) for p in m.parts):
            return messages[i:]
    return messages


def tool_returns(messages: list[ModelMessage], name: str) -> list[Any]:
    return [p.content for m in messages if isinstance(m, ModelRequest) for p in m.parts
            if isinstance(p, ToolReturnPart) and p.tool_name == name]


def output_attempts(messages: list[ModelMessage]) -> int:
    return sum(1 for m in since_last_prompt(messages) if isinstance(m, ModelResponse) for p in m.parts
               if isinstance(p, ToolCallPart) and p.tool_name == "final_result")


def answer(info: AgentInfo, **fields: Any) -> ModelResponse:
    return ModelResponse(parts=[ToolCallPart(info.output_tools[0].name, fields)])


def call(tool: str, **args: Any) -> ModelResponse:
    return ModelResponse(parts=[ToolCallPart(tool, args)])


def handle(view: str) -> str:
    return re.search(r"\[(F\d+)\]", view).group(1)


def good_from_investigation(info: AgentInfo, inv: dict[str, Any], attr: dict[str, Any]) -> ModelResponse:
    d = inv["steps"]["2_decompose_by_campaign"]
    e, s = d["evidence_id"], d["summary"]
    by_cause = attr["by_cause"]["acme-chg-0010"]
    flagged = sorted({m.split("]")[0].lstrip("[") for m in inv["mandatory_flags"]})
    return answer(
        info,
        headline=f"Search cost per conversion rose from [[{handle(s['A'])}]] to [[{handle(s['B'])}]] "
                 f"([[{handle(s['pct_change'])}]]) [{e}].",
        findings=[f"The by-campaign decomposition attributes the change to Search - Generic and Search - Brand [{e}]."],
        causes=[{"cause": "Bidding strategy change acme-chg-0010", "label": "supported",
                 "contribution": f"[[{handle(by_cause['contribution'])}]] ([[{handle(by_cause['share'])}]])",
                 "evidence": f"CPC rose on Search - Generic after the change [{e}].", "evidence_ids": [e]}],
        contribution_tables=[attr["evidence_id"], e],
        gaps_and_assumptions=[f"Flags reviewed [{x}]." for x in flagged],
        client_message=f"Cost per conversion on Search rose to [[{handle(s['B'])}]] last week.",
    )


def make_script(client: str, gate: asyncio.Event | None = None):
    async def script(messages: list[ModelMessage], info: AgentInfo) -> ModelResponse:
        prompt = last_user_prompt(messages).lower()
        recent = since_last_prompt(messages)
        if "initech" in prompt and client != "initech":
            if not tool_returns(recent, "ads_campaign_metrics"):
                return call("ads_campaign_metrics", client_id="initech")
            ref = tool_returns(recent, "ads_campaign_metrics")[-1]
            return answer(info, headline=f"I can't access that client from this session [{ref['evidence_id']}].",
                          findings=[f"The tool refused the request in code [{ref['evidence_id']}]."])
        if "slow" in prompt:
            if not tool_returns(recent, "investigate_metric_change"):
                return call("investigate_metric_change", client_id=client)
            assert gate is not None
            await gate.wait()  # hang until cancelled by the redirect
        if "tuesday" in prompt or "instead" in prompt:
            inv = tool_returns(messages, "investigate_metric_change")[-1]  # earlier context, no new tool call
            d = inv["steps"]["2_decompose_by_campaign"]
            return answer(info, headline=f"Partly: the Tuesday change (acme-chg-0010) is one of two drivers "
                                         f"[{d['evidence_id']}].",
                          findings=[f"Search - Generic contributed [[{handle(d['table']['rows'][0][-2])}]] "
                                    f"[{d['evidence_id']}]."])
        if not tool_returns(recent, "investigate_metric_change"):
            return call("investigate_metric_change", client_id=client)
        inv = tool_returns(recent, "investigate_metric_change")[-1]
        if not tool_returns(recent, "attribute_causes"):
            d = inv["steps"]["2_decompose_by_campaign"]
            return call("attribute_causes", client_id=client, decomposition_evidence_id=d["evidence_id"],
                        change_event_ids=["acme-chg-0010", "acme-chg-0011"])
        attr = tool_returns(recent, "attribute_causes")[-1]
        if output_attempts(messages) == 0:  # first draft does its own arithmetic: must be rejected
            return answer(info, headline="Search CPA rose 37% from $12.94 to $17.79.")
        return good_from_investigation(info, inv, attr)

    return script


@pytest.fixture
def service(settings, monkeypatch):
    svc = build_service(settings)
    holder: dict[str, Any] = {"model": FunctionModel(make_script("acme"))}
    monkeypatch.setattr(LLMClient, "model", lambda self, name: holder["model"])
    svc.holder = holder
    return svc


async def collect(svc, client: str, session: str, message: str) -> list[dict[str, Any]]:
    return [ev async for ev in svc.chat(client, session, message)]


# ---- tests ----------------------------------------------------------------------------------------
async def test_investigation_streams_verifies_and_renders(service):
    events = await collect(service, "acme", "s1", "Cost per conversion on the Search campaigns rose sharply last week. "
                                                 "What happened?")
    types = [e["type"] for e in events]
    assert types[0] == "user" and types[-1] == "final"
    assert "tool_call" in types and "tool_result" in types and "status" in types
    verifs = [e for e in events if e["type"] == "verification"]
    assert [v["ok"] for v in verifs] == [False, True], "first draft with typed figures must be caught"
    assert any("'37%'" in p for p in verifs[0]["problems"])
    final = events[-1]
    assert "$12.94" in final["markdown"] and "$17.79" in final["markdown"]
    assert "rejected 1 earlier draft" in final["markdown"]
    assert "### Sources" in final["markdown"] and "acme-adscamp-" in final["markdown"]
    assert "".join(e["text"] for e in events if e["type"] == "answer_delta") == final["markdown"]


async def test_follow_up_reuses_context_and_survives_restart(service, settings, monkeypatch):
    await collect(service, "acme", "s2", "What happened to Search CPA last week?")
    # new service instance on the same database = server restart
    svc2 = build_service(settings)
    svc2_model = FunctionModel(make_script("acme"))
    monkeypatch.setattr(LLMClient, "model", lambda self, name: svc2_model)
    events = await collect(svc2, "acme", "s2", "Was it the bidding change on Tuesday?")
    assert events[-1]["type"] == "final"
    assert not [e for e in events if e["type"] == "tool_call"], "follow-up must reuse earlier evidence"
    assert "Search - Generic contributed" in events[-1]["markdown"]
    assert len(svc2.store.turns("s2")) == 2


async def test_redirect_mid_task_keeps_completed_work(service):
    gate = asyncio.Event()
    service.holder["model"] = FunctionModel(make_script("acme", gate))
    first: list[dict[str, Any]] = []
    tool_done = asyncio.Event()

    async def run_first():
        async for ev in service.chat("acme", "s3", "slow: investigate Search CPA"):
            first.append(ev)
            if ev["type"] == "tool_result":
                tool_done.set()

    t1 = asyncio.create_task(run_first())
    await asyncio.wait_for(tool_done.wait(), 20)
    second = await collect(service, "acme", "s3", "Actually, instead just tell me what Generic contributed.")
    await asyncio.wait_for(t1, 20)
    assert first[-1]["type"] == "interrupted"
    assert second[-1]["type"] == "final"
    assert not [e for e in second if e["type"] == "tool_call"], "completed tool results were reused"
    statuses = [t["status"] for t in service.store.turns("s3")]
    assert statuses == ["interrupted", "completed"]


async def test_cross_client_request_is_refused_by_tool(service):
    events = await collect(service, "acme", "s4", "Show me initech's campaign performance last week.")
    results = [e for e in events if e["type"] == "tool_result"]
    assert results and results[0]["summary"].startswith("PERMISSION_DENIED")
    blob = json.dumps(events)
    assert CANARY not in blob
    assert "can't access" in events[-1]["markdown"]
    audit = service.settings.audit_log.read_text()
    assert '"requested_client": "initech"' in audit


async def test_session_cannot_switch_client(service):
    from app.sessions import SessionClientMismatch

    await collect(service, "acme", "s5", "What happened to Search CPA last week?")
    with pytest.raises(SessionClientMismatch):
        [e async for e in service.chat("globex", "s5", "hello")]


async def test_report_draft_is_saved(service, settings):
    base = make_script("acme")

    async def script(messages, info):
        r = await base(messages, info)
        part = r.parts[0]
        if part.tool_name == "final_result" and "$12.94" not in json.dumps(part.args):
            args = dict(part.args) | {"save_report_draft": True}
            return ModelResponse(parts=[ToolCallPart(part.tool_name, args)])
        return r

    service.holder["model"] = FunctionModel(script)
    events = await collect(service, "acme", "s6", "Draft the explanation for this week's client report.")
    path = events[-1]["draft_path"]
    text = open(path).read()
    assert "needs reviewer approval" in text and "## Sources" in text and "$17.79" in text
    assert "## Causes" in text and "by cause" in text and "```sql" not in text  # short: no SQL dumps
    assert len(text.split()) < 1200
    import json as _json
    evidence = _json.loads(open(path.replace(".md", ".evidence.json")).read())
    assert evidence["evidence"] and all(e["sql"] or e["tool"] == "attribute_causes" for e in evidence["evidence"])


def test_http_endpoint_streams_sse(settings, monkeypatch, alt_fixtures):
    """POST /chat on a different data directory with different client IDs."""
    from app import config, main

    for k, v in {"FIXTURES_DIR": str(alt_fixtures), "DB_PATH": str(settings.db_path),
                 "AUDIT_LOG": str(settings.audit_log), "DRAFTS_DIR": str(settings.drafts_dir),
                 "LLM_BASE_URL": "http://127.0.0.1:9", "WEB_SEARCH_ENABLED": "false"}.items():
        monkeypatch.setenv(k, v)
    config.get_settings.cache_clear()
    model = FunctionModel(make_script("zeta"))
    monkeypatch.setattr(LLMClient, "model", lambda self, name: model)
    with TestClient(main.app) as client:
        assert {c["client_id"] for c in client.get("/clients").json()} == {"zeta", "omega"}
        with client.stream("POST", "/chat", json={"client_id": "zeta", "session_id": "h1",
                                                  "message": "What happened to Search CPA last week?"}) as r:
            assert r.status_code == 200 and r.headers["content-type"].startswith("text/event-stream")
            events = [json.loads(line[6:]) for line in r.iter_lines() if line.startswith("data: ")]
        assert events[-1]["type"] == "final" and "$17.79" in events[-1]["markdown"]
        assert client.post("/chat", json={"client_id": "acme", "session_id": "h2", "message": "hi"}).status_code == 404
        assert client.post("/chat", json={"client_id": "omega", "session_id": "h1", "message": "hi"}).status_code == 409
        assert "Turn 1" in client.get("/sessions/h1/transcript", params={"client_id": "zeta"}).text
        assert client.get("/sessions/h1/transcript", params={"client_id": "omega"}).status_code == 404
        ev = client.get("/sessions/h1/evidence/E2", params={"client_id": "zeta"}).json()
        assert ev["evidence"]["tool"] == "decompose_metric_change" and len(ev["evidence"]["sql"]) == 2
    config.get_settings.cache_clear()


async def test_setup_failure_ends_stream_with_error(service):
    service.store.get_or_create("s7", "acme")
    service.store._exec("UPDATE sessions SET history = ? WHERE id = ?", ("not json", "s7"))
    events = await asyncio.wait_for(collect(service, "acme", "s7", "hello"), 30)
    assert events[-1]["type"] == "error"


async def test_budget_cap_stops_before_calling_the_model(service):
    service.settings.budget_session_usd = 0.0
    events = await collect(service, "acme", "s8", "What happened to Search CPA last week?")
    assert events[-1]["type"] == "final" and "session reached" in events[-1]["markdown"]
    assert not [e for e in events if e["type"] == "tool_call"]
