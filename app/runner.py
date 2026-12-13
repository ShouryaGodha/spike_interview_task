"""Runs chat turns: one agent run per message, streamed as events, persisted, and redirectable.

A new message for a session whose previous turn is still running cancels that turn (completed tool calls
and their evidence are kept) and starts a new turn from the saved history, so the user can redirect
work in progress.
"""

from __future__ import annotations

import asyncio
import json
import logging
import re
import uuid
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, AsyncIterator

from pydantic_ai import Agent
from pydantic_ai.exceptions import (
    ContentFilterError,
    RunCancelled,
    UnexpectedModelBehavior,
    UsageLimitExceeded,
)
from pydantic_ai.messages import (
    FunctionToolCallEvent,
    FunctionToolResultEvent,
    ModelRequest,
    ModelResponse,
    TextPart,
    UserPromptPart,
    repair_messages,
)
from pydantic_ai.usage import UsageLimits

from app.agent import TurnDeps
from app.answer import Answer
from app.config import Settings
from app.data.sandbox import ClientDBRegistry
from app.data.source import DataSource
from app.llm import BudgetExceeded, LLMClient, TurnMeter, current_turn
from app.render import render_answer, render_draft, render_evidence_pack
from app.sessions import SessionStore
from app.tools.context import ToolContext

log = logging.getLogger("runner")
TERMINAL = {"final", "error", "interrupted"}


class UnknownClientError(Exception):
    pass


class _Redirected(Exception):
    def __init__(self, messages: list) -> None:
        super().__init__("redirected")
        self.messages = messages


@dataclass
class ActiveTurn:
    turn_id: str
    task: asyncio.Task
    queue: asyncio.Queue
    agent_run: Any = None
    phase: str = "starting"  # starting | model | tools | done
    stop_requested: bool = False

    def cancel(self) -> None:
        """Stop at a safe point. While tools run, let them finish so their results are kept; while waiting
        on the model, stop immediately (nothing completed is lost)."""
        self.stop_requested = True
        if self.agent_run is None:
            self.task.cancel()
        elif self.phase == "model":
            self.agent_run.cancel()  # pydantic-ai keeps completed work in RunCancelled.all_messages()


def _summarise_result(content: Any) -> str:
    if isinstance(content, dict):
        if content.get("status"):
            return f"{content['status']}: {content.get('error') or content.get('message', '')}"[:300]
        eids = sorted({v for k, v in _walk(content) if k == "evidence_id"}, key=lambda x: int(x[1:]))
        flags = content.get("mandatory_flags") or content.get("flags") or []
        s = f"evidence {', '.join(eids)}" if eids else "ok"
        if flags:
            s += f"; {len(flags)} flag(s)"
        return s
    return str(content)[:200]


def _walk(obj: Any):
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield k, v
            yield from _walk(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from _walk(v)


class ChatService:
    def __init__(self, settings: Settings, source: DataSource, registry: ClientDBRegistry, store: SessionStore,
                 llm: LLMClient, agent: Agent[TurnDeps, Answer]) -> None:
        self.settings, self.source, self.registry, self.store = settings, source, registry, store
        self.llm, self.agent = llm, agent
        self.active: dict[str, ActiveTurn] = {}
        self._locks: dict[str, asyncio.Lock] = {}

    def open_session(self, client_id: str, session_id: str) -> dict[str, Any]:
        """Validate the client and bind the session to it. Raises before any streaming starts."""
        if client_id not in self.source.list_clients():
            raise UnknownClientError("unknown client_id")
        return self.store.get_or_create(session_id, client_id)

    async def chat(self, client_id: str, session_id: str, message: str) -> AsyncIterator[dict[str, Any]]:
        self.open_session(client_id, session_id)
        lock = self._locks.setdefault(session_id, asyncio.Lock())
        async with lock:  # one hand-over at a time per session
            prev = self.active.get(session_id)
            if prev and not prev.task.done():
                prev.cancel()
                yield {"type": "status", "message": "Stopping the previous request at a safe point…"}
                for _ in range(4):  # let running tools finish (up to a minute), with heartbeats meanwhile
                    done, _pending = await asyncio.wait({prev.task}, timeout=15)
                    if done:
                        break
                    yield {"type": "heartbeat"}
                if not prev.task.done():  # never let two turns of one session run at once
                    log.warning("previous turn did not stop in time; cancelling it")
                    prev.task.cancel()
                    await asyncio.wait({prev.task}, timeout=5)
                redirected = True
            else:
                redirected = False
            turn_id = "t-" + uuid.uuid4().hex[:10]
            queue: asyncio.Queue = asyncio.Queue()
            task = asyncio.create_task(self._run_turn(client_id, session_id, turn_id, message, queue, redirected))
            self.active[session_id] = ActiveTurn(turn_id, task, queue)
        while True:
            try:
                ev = await asyncio.wait_for(queue.get(), timeout=15)
            except asyncio.TimeoutError:
                yield {"type": "heartbeat"}
                continue
            yield ev
            if ev.get("type") in TERMINAL:
                break

    async def _run_turn(self, client_id: str, session_id: str, turn_id: str, message: str, queue: asyncio.Queue,
                        redirected: bool) -> None:
        loop = asyncio.get_running_loop()
        seq = 0

        def deliver(ev: dict[str, Any]) -> None:
            nonlocal seq
            seq += 1
            ev = {"turn_id": turn_id, "seq": seq, **ev}
            queue.put_nowait(ev)
            if ev["type"] not in ("answer_delta", "heartbeat"):
                try:
                    self.store.add_event(session_id, turn_id, seq, ev)
                except Exception:  # transcript logging must never break a turn
                    log.exception("event log failed")

        def emit(ev: dict[str, Any]) -> None:  # safe from tool worker threads
            loop.call_soon_threadsafe(deliver, ev)

        model_name = self.llm.model_name_for_turn()
        meter = TurnMeter(session_id, turn_id, model_name, emit)
        current_turn.set(meter)
        self.store.start_turn(session_id, turn_id, message, model_name)
        deliver({"type": "user", "message": message, "client_id": client_id, "session_id": session_id})
        if redirected:
            deliver({"type": "status", "message": "Previous request interrupted; continuing with the earlier "
                                                  "evidence and your new instruction."})
        history: list = []
        ledger = None
        deps = None
        run = None
        try:
            history = self.store.load_history(session_id)
            db = self.registry.get(client_id)
            ledger = self.store.load_ledger(session_id, str(db.meta.get("currency") or "USD"))
            tool_ctx = ToolContext(session_id, client_id, self.registry, ledger, self.settings, emit=emit)
            deps = TurnDeps(tool_ctx, evidence_before=set(ledger.evidence), emit=emit)
            deliver({"type": "status", "message": f"Working on it (model {model_name}; "
                                                  f"{len(history)} earlier messages in context)."})
            self.llm.spend.check(meter)
            async with self.agent.iter(
                message, message_history=history, deps=deps, model=self.llm.model(model_name),
                model_settings=self.llm.model_settings(model_name),
                usage_limits=UsageLimits(request_limit=self.settings.max_model_requests_per_turn,
                                         tool_calls_limit=self.settings.max_tool_calls_per_turn),
            ) as run:
                active = self.active[session_id]
                active.agent_run = run
                step = 0
                pending: list = []
                async for node in run:
                    if active.stop_requested and not Agent.is_end_node(node):
                        # Redirected while tools were running. Their results sit in the next model request,
                        # which has not been sent yet: keep it so the completed work is not lost.
                        if Agent.is_model_request_node(node):
                            pending = [node.request]
                        break
                    if Agent.is_model_request_node(node):
                        self.llm.spend.check(meter)
                        active.phase = "model"
                        step += 1
                        deliver({"type": "status", "message": f"Thinking (model step {step})…"})
                    elif Agent.is_call_tools_node(node):
                        active.phase = "tools"
                        async with node.stream(run.ctx) as stream:
                            async for event in stream:
                                if isinstance(event, FunctionToolCallEvent):
                                    args = event.part.args_as_dict() if hasattr(event.part, "args_as_dict") else {}
                                    deliver({"type": "tool_call", "tool": event.part.tool_name,
                                             "args": {k: (v if len(str(v)) < 300 else str(v)[:300] + "…")
                                                      for k, v in (args or {}).items()}})
                                elif isinstance(event, FunctionToolResultEvent):
                                    content = getattr(event.part, "content", None)
                                    deliver({"type": "tool_result", "tool": getattr(event.part, "tool_name", ""),
                                             "summary": _summarise_result(content)})
            if run.result is None:
                if active.stop_requested:
                    raise _Redirected(run.all_messages() + pending)
                raise RuntimeError("agent run ended without a result")
            answer: Answer = run.result.output
            md = render_answer(answer, ledger, db.meta, turn_evidence_ids=deps.turn_evidence_ids(),
                               verification_note=self._verification_note(deps))
            draft_path = None
            if answer.save_report_draft:
                draft_path = self._save_draft(client_id, session_id, turn_id, render_draft(answer, ledger, db.meta),
                                              db.meta, ledger)
                md += f"\n**Report draft saved:** `{draft_path}` (status: needs reviewer approval)\n"
            self.store.save_history(session_id, run.result.all_messages())
            self.store.save_ledger(ledger)
            self.store.finish_turn(turn_id, status="completed", answer_json=answer.model_dump_json(),
                                   answer_markdown=md, verification=deps.verification, cost_usd=meter.cost_usd,
                                   llm_calls=meter.calls, draft_path=draft_path)
            for i in range(0, len(md), 600):
                deliver({"type": "answer_delta", "text": md[i:i + 600]})
            deliver({"type": "final", "markdown": md, "answer": answer.model_dump(), "draft_path": draft_path,
                     "verification": deps.verification, "cost_usd": round(meter.cost_usd, 4),
                     "llm_calls": meter.calls, "model": model_name})
        except (RunCancelled, _Redirected) as exc:
            # Keep completed tool results; close out calls that never finished so the next prompt can run.
            msgs = exc.all_messages() if isinstance(exc, RunCancelled) else exc.messages
            if len(msgs) < len(history):  # stopped before the run recorded anything: keep the old history
                msgs = history
            self.store.save_history(session_id, repair_messages(msgs))
            self.store.save_ledger(ledger)
            self.store.finish_turn(turn_id, status="interrupted", verification=deps.verification,
                                   cost_usd=meter.cost_usd, llm_calls=meter.calls)
            deliver({"type": "interrupted", "message": "Interrupted by a newer message in this session; completed "
                                                       "tool results were kept."})
        except asyncio.CancelledError:
            if ledger is not None:
                self.store.save_ledger(ledger)
            self.store.finish_turn(turn_id, status="interrupted", cost_usd=meter.cost_usd, llm_calls=meter.calls)
            deliver({"type": "interrupted", "message": "Interrupted before any work was recorded."})
        except (UnexpectedModelBehavior, UsageLimitExceeded, BudgetExceeded) as exc:
            if isinstance(exc, ContentFilterError):
                reason = "the model provider's safety filter declined this request"
            elif isinstance(exc, UsageLimitExceeded):
                reason = "the per-turn step limit was reached"
            elif isinstance(exc, BudgetExceeded):
                reason = str(exc)
            else:
                reason = "the answer did not pass verification after retries"
            turn_ids = sorted(deps.turn_evidence_ids(), key=lambda x: (x[0], int(x[1:])))
            md = render_evidence_pack(ledger, db.meta, turn_ids, reason) if turn_ids else (
                f"## No answer\n\n_{reason[0].upper() + reason[1:]}. No figures are shown because none were "
                f"verified. This session can only use {db.meta.get('client_name')} ({client_id}) data; the tools "
                "and the SQL sandbox refuse any other client's data in code._\n")
            self._save_fallback_history(session_id, history, message, reason)
            self.store.save_ledger(ledger)
            self.store.finish_turn(turn_id, status="fallback", answer_markdown=md, verification=deps.verification,
                                   cost_usd=meter.cost_usd, llm_calls=meter.calls)
            for i in range(0, len(md), 600):
                deliver({"type": "answer_delta", "text": md[i:i + 600]})
            deliver({"type": "final", "markdown": md, "answer": None, "fallback_reason": reason,
                     "verification": deps.verification, "cost_usd": round(meter.cost_usd, 4),
                     "llm_calls": meter.calls, "model": model_name})
        except Exception as exc:
            log.exception("turn failed")
            if ledger is not None:
                self.store.save_ledger(ledger)
            self.store.finish_turn(turn_id, status="error", verification=deps.verification if deps else None,
                                   cost_usd=meter.cost_usd, llm_calls=meter.calls)
            deliver({"type": "error", "message": f"The turn failed ({type(exc).__name__}). Details are in the "
                                                 "server log; no answer was produced."})

    def _verification_note(self, deps: TurnDeps) -> str:
        if not deps.verification:
            return ""
        last = deps.verification[-1]
        caught = [p for v in deps.verification[:-1] for p in v["problems"]]
        note = (f"Verification: {last['facts_checked']} figures and {last['citations_checked']} citations checked "
                "against tool output; every figure above was printed from a tool result.")
        if caught:
            note += f" The verifier rejected {len(deps.verification) - 1} earlier draft(s): " + " | ".join(caught[:3])
        return note

    def _save_fallback_history(self, session_id: str, history: list, message: str, reason: str) -> None:
        msgs = list(history) + [
            ModelRequest(parts=[UserPromptPart(content=message)]),
            ModelResponse(parts=[TextPart(content=f"(No verified answer for this request: {reason}.)")]),
        ]
        self.store.save_history(session_id, msgs)

    def _save_draft(self, client_id: str, session_id: str, turn_id: str, md: str, meta: dict[str, Any],
                    ledger: Any = None) -> str:
        day = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        folder = Path(self.settings.drafts_dir) / client_id
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / f"{day}-{re.sub(r'[^A-Za-z0-9_-]', '_', session_id)}-{turn_id}.md"
        header = (f"# Client report draft — {meta.get('client_name')}\n\n"
                  f"**Status:** DRAFT — needs reviewer approval before sending.  \n"
                  f"**Prepared by:** marketing investigation agent (session `{session_id}`, turn `{turn_id}`)  \n"
                  f"**Data:** Google Ads {meta.get('google_ads_customer_id')}, GA4 {meta.get('ga4_property')}, "
                  f"{meta.get('data_start')} to {meta.get('data_end')}  \n"
                  "**How to review:** every figure below is printed from a tool result; Sources lists the tool, "
                  "filters and source row IDs behind each one.\n\n"
                  "- [ ] Figures checked  \n- [ ] Cause labels agreed  \n- [ ] Approved to send\n\n---\n\n")
        path.write_text(header + md, encoding="utf-8")
        if ledger is not None:  # the full evidence behind the draft, so it can be reviewed on its own
            cited = set(re.findall(r"\[((?:E|W)\d+)\]", md))
            records = [asdict(ev) for eid, ev in ledger.evidence.items() if eid in cited]
            facts = [asdict(f) for f in ledger.facts.values() if f.evidence_id in cited]
            path.with_suffix(".evidence.json").write_text(
                json.dumps({"session_id": session_id, "turn_id": turn_id, "evidence": records, "facts": facts},
                           indent=1, default=str), encoding="utf-8")
        return str(path)

    def transcript(self, session_id: str) -> str:
        sess = self.store.get(session_id)
        if not sess:
            return ""
        out = [f"# Transcript — session `{session_id}` (client `{sess['client_id']}`)\n",
               f"_Created {sess['created_at']}_\n"]
        turns = {t["id"]: t for t in self.store.turns(session_id)}
        current = None
        for ev in self.store.events(session_id):
            if ev["turn_id"] != current:
                current = ev["turn_id"]
                t = turns.get(current, {})
                out.append(f"\n---\n\n## Turn {t.get('seq', '?')} ({t.get('status', '?')}, model "
                           f"{t.get('model', '?')}, {t.get('llm_calls', 0)} LLM calls, "
                           f"${(t.get('cost_usd') or 0):.4f})\n")
            typ = ev.get("type")
            if typ == "user":
                out.append(f"**Account manager:** {ev['message']}\n\n**Agent progress (streamed):**\n")
            elif typ == "status":
                out.append(f"- _{ev['message']}_")
            elif typ == "tool_call":
                out.append(f"- tool call `{ev['tool']}` `{json.dumps(ev.get('args', {}), default=str)[:400]}`")
            elif typ == "tool_result":
                out.append(f"  - result: {ev['summary']}")
            elif typ == "verification":
                state = "passed" if ev["ok"] else "REJECTED"
                out.append(f"- verification attempt {ev['attempt']}: **{state}** "
                           f"({ev['facts_checked']} figures, {ev['citations_checked']} citations)")
                for p in ev["problems"]:
                    out.append(f"  - caught: {p}")
            elif typ == "interrupted":
                out.append(f"- **interrupted:** {ev['message']}")
            elif typ == "error":
                out.append(f"- **error:** {ev['message']}")
            elif typ == "final":
                out.append("\n**Agent answer:**\n\n" + ev["markdown"])
        return "\n".join(out) + "\n"
