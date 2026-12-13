"""HTTP API: POST /chat streams the agent's work as Server-Sent Events."""

from __future__ import annotations

import json
import logging
import re
from contextlib import asynccontextmanager
from dataclasses import asdict
from pathlib import Path
from typing import Any, AsyncIterator

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse, PlainTextResponse, StreamingResponse
from pydantic import BaseModel, Field

from app.agent import build_agent
from app.config import Settings, get_settings
from app.data.sandbox import ClientDBRegistry
from app.data.source import FixtureDataSource
from app.llm import LLMClient, SpendLedger
from app.runner import ChatService, UnknownClientError
from app.sessions import SessionClientMismatch, SessionStore

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
log = logging.getLogger("api")
STATIC = Path(__file__).parent / "static"
SESSION_RE = re.compile(r"^[A-Za-z0-9_\-.]{1,80}$")


def build_service(settings: Settings) -> ChatService:
    source = FixtureDataSource(settings.fixtures_dir)
    store = SessionStore(settings.db_path)
    spend = SpendLedger(settings, record=lambda m, u: store.record_usage(m.session_id, m.turn_id, u),
                        session_spend=store.session_spend)
    llm = LLMClient(settings, spend)
    return ChatService(settings, source, ClientDBRegistry(source), store, llm, build_agent())


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    service = build_service(settings)
    await service.llm.spend.refresh_key_spend()
    app.state.service = service
    log.info("fixtures=%s clients=%s model=%s fast=%s remaining=$%.2f", settings.fixtures_dir.resolve(),
             len(service.source.list_clients()), settings.llm_model, settings.llm_model_fast,
             service.llm.spend.remaining())
    yield
    await service.llm.aclose()


app = FastAPI(title="Marketing investigation agent", lifespan=lifespan)


class ChatRequest(BaseModel):
    client_id: str = Field(min_length=1, max_length=64)
    session_id: str = Field(min_length=1, max_length=80)
    message: str = Field(min_length=1, max_length=4000)


def _sse(ev: dict[str, Any]) -> str:
    if ev.get("type") == "heartbeat":
        return ": keep-alive\n\n"
    return f"event: {ev.get('type', 'message')}\ndata: {json.dumps(ev, default=str)}\n\n"


@app.post("/chat")
async def chat(req: ChatRequest, request: Request) -> StreamingResponse:
    service: ChatService = request.app.state.service
    if not SESSION_RE.match(req.session_id):
        raise HTTPException(400, "session_id may contain letters, digits, '-', '_' and '.' only")
    try:
        service.open_session(req.client_id, req.session_id)
    except UnknownClientError:
        raise HTTPException(404, "unknown client_id")
    except SessionClientMismatch as exc:
        raise HTTPException(409, str(exc))

    async def stream() -> AsyncIterator[str]:
        async for ev in service.chat(req.client_id, req.session_id, req.message):
            yield _sse(ev)

    return StreamingResponse(stream(), media_type="text/event-stream",
                             headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


@app.get("/")
async def index() -> FileResponse:
    return FileResponse(STATIC / "index.html")


@app.get("/clients")
async def clients(request: Request) -> list[dict[str, str]]:
    """For the demo UI's client picker."""
    service: ChatService = request.app.state.service
    out = []
    for c in service.source.list_clients():
        try:
            name = str(service.source.load_meta(c).get("client_name", c))
        except Exception:  # one bad client folder must not break the picker for the others
            log.warning("could not read meta for client %s", c)
            name = c
        out.append({"client_id": c, "client_name": name})
    return out


@app.get("/health")
async def health(request: Request) -> dict[str, Any]:
    service: ChatService = request.app.state.service
    s = service.settings
    return {"ok": True, "fixtures_dir": str(s.fixtures_dir), "model": s.llm_model, "fast_model": s.llm_model_fast,
            "model_for_next_turn": service.llm.model_name_for_turn(),
            "budget_remaining_usd": round(service.llm.spend.remaining(), 4),
            "spent_usd": round(service.llm.spend.spent_total, 4)}


def _owned_session(service: ChatService, session_id: str, client_id: str) -> dict[str, Any]:
    """Read endpoints are client-scoped like /chat: the caller must name the session's client."""
    sess = service.store.get(session_id)
    if not sess or sess["client_id"] != client_id:
        raise HTTPException(404, "unknown session for this client")
    return sess


@app.get("/sessions/{session_id}")
async def session(session_id: str, client_id: str, request: Request) -> JSONResponse:
    service: ChatService = request.app.state.service
    sess = _owned_session(service, session_id, client_id)
    steps: dict[str, list[dict[str, Any]]] = {}
    for ev in service.store.events(session_id):
        if ev.get("type") in ("status", "tool_call", "tool_result", "verification", "interrupted", "error"):
            steps.setdefault(ev["turn_id"], []).append(ev)
    turns = [{**{k: v for k, v in t.items() if k != "answer_json"}, "events": steps.get(t["id"], [])}
             for t in service.store.turns(session_id)]
    return JSONResponse({"session": sess, "turns": turns,
                         "spend_usd": round(service.store.session_spend(session_id), 4)})


@app.get("/sessions/{session_id}/evidence/{evidence_id}")
async def evidence(session_id: str, evidence_id: str, client_id: str, request: Request) -> JSONResponse:
    """Full evidence record (all SQL, every source row ID, facts) for reviewers."""
    service: ChatService = request.app.state.service
    _owned_session(service, session_id, client_id)
    ledger = service.store.load_ledger(session_id, "USD")
    ev = ledger.evidence.get(evidence_id)
    if ev is None:
        raise HTTPException(404, "unknown evidence id")
    facts = [asdict(f) for f in ledger.facts.values() if f.evidence_id == evidence_id]
    return JSONResponse(json.loads(json.dumps({"evidence": asdict(ev), "facts": facts}, default=str)))


@app.get("/sessions/{session_id}/transcript", response_class=PlainTextResponse)
async def transcript(session_id: str, client_id: str, request: Request) -> str:
    service: ChatService = request.app.state.service
    _owned_session(service, session_id, client_id)
    return service.transcript(session_id)


def run() -> None:
    import uvicorn

    uvicorn.run("app.main:app", host="127.0.0.1", port=8080)  # local only: there is no user authentication


if __name__ == "__main__":
    run()
