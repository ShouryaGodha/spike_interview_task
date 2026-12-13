"""Durable session store (SQLite): sessions bound to one client, message history, evidence ledger,
turns, streamed events (for transcripts) and LLM usage."""

from __future__ import annotations

import json
import sqlite3
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from pydantic_ai.messages import ModelMessage, ModelMessagesTypeAdapter

from app.evidence import Ledger

SCHEMA = """
CREATE TABLE IF NOT EXISTS sessions (
  id TEXT PRIMARY KEY, client_id TEXT NOT NULL, created_at TEXT NOT NULL, updated_at TEXT NOT NULL,
  history TEXT, ledger TEXT
);
CREATE TABLE IF NOT EXISTS turns (
  id TEXT PRIMARY KEY, session_id TEXT NOT NULL, seq INTEGER NOT NULL, user_message TEXT NOT NULL,
  status TEXT NOT NULL, model TEXT, answer_json TEXT, answer_markdown TEXT, verification TEXT,
  cost_usd REAL DEFAULT 0, llm_calls INTEGER DEFAULT 0, draft_path TEXT, started_at TEXT, finished_at TEXT
);
CREATE TABLE IF NOT EXISTS events (
  session_id TEXT NOT NULL, turn_id TEXT NOT NULL, seq INTEGER NOT NULL, ts TEXT NOT NULL, event TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS usage (
  session_id TEXT NOT NULL, turn_id TEXT NOT NULL, ts TEXT NOT NULL, model TEXT, status INTEGER,
  cost_usd REAL, latency_s REAL
);
CREATE INDEX IF NOT EXISTS idx_turns_session ON turns(session_id, seq);
CREATE INDEX IF NOT EXISTS idx_events_session ON events(session_id, turn_id, seq);
"""


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class SessionClientMismatch(Exception):
    pass


class SessionStore:
    def __init__(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self._con = sqlite3.connect(str(path), check_same_thread=False)
        self._con.row_factory = sqlite3.Row
        self._lock = threading.Lock()
        with self._lock:
            self._con.execute("PRAGMA journal_mode=WAL")
            self._con.executescript(SCHEMA)
            # A turn still marked running was cut off by a crash or restart: record it as interrupted.
            self._con.execute("UPDATE turns SET status = 'interrupted' WHERE status = 'running'")
            self._con.commit()

    def _exec(self, sql: str, params: tuple = ()) -> sqlite3.Cursor:
        with self._lock:
            cur = self._con.execute(sql, params)
            self._con.commit()
            return cur

    def _one(self, sql: str, params: tuple = ()) -> sqlite3.Row | None:
        with self._lock:
            return self._con.execute(sql, params).fetchone()

    def _all(self, sql: str, params: tuple = ()) -> list[sqlite3.Row]:
        with self._lock:
            return self._con.execute(sql, params).fetchall()

    # ---- sessions ------------------------------------------------------------------------------
    def get_or_create(self, session_id: str, client_id: str) -> dict[str, Any]:
        row = self._one("SELECT id, client_id, created_at FROM sessions WHERE id = ?", (session_id,))
        if row is None:
            t = now()
            self._exec("INSERT INTO sessions (id, client_id, created_at, updated_at) VALUES (?, ?, ?, ?)",
                       (session_id, client_id, t, t))
            return {"id": session_id, "client_id": client_id, "created_at": t, "new": True}
        if row["client_id"] != client_id:
            raise SessionClientMismatch(
                f"session {session_id!r} is bound to a different client; start a new session_id")
        return {"id": row["id"], "client_id": row["client_id"], "created_at": row["created_at"], "new": False}

    def get(self, session_id: str) -> dict[str, Any] | None:
        row = self._one("SELECT id, client_id, created_at, updated_at FROM sessions WHERE id = ?", (session_id,))
        return dict(row) if row else None

    def load_history(self, session_id: str) -> list[ModelMessage]:
        row = self._one("SELECT history FROM sessions WHERE id = ?", (session_id,))
        if not row or not row["history"]:
            return []
        return list(ModelMessagesTypeAdapter.validate_json(row["history"]))

    def save_history(self, session_id: str, messages: list[ModelMessage]) -> None:
        self._exec("UPDATE sessions SET history = ?, updated_at = ? WHERE id = ?",
                   (ModelMessagesTypeAdapter.dump_json(messages).decode(), now(), session_id))

    def load_ledger(self, session_id: str, currency: str) -> Ledger:
        row = self._one("SELECT ledger FROM sessions WHERE id = ?", (session_id,))
        if row and row["ledger"]:
            return Ledger.from_dict(json.loads(row["ledger"]))
        return Ledger(session_id, currency)

    def save_ledger(self, ledger: Ledger) -> None:
        self._exec("UPDATE sessions SET ledger = ?, updated_at = ? WHERE id = ?",
                   (json.dumps(ledger.to_dict(), default=str), now(), ledger.session_id))

    # ---- turns ---------------------------------------------------------------------------------
    def start_turn(self, session_id: str, turn_id: str, message: str, model: str) -> int:
        row = self._one("SELECT COALESCE(MAX(seq), 0) AS n FROM turns WHERE session_id = ?", (session_id,))
        seq = int(row["n"]) + 1
        self._exec("INSERT INTO turns (id, session_id, seq, user_message, status, model, started_at) "
                   "VALUES (?, ?, ?, ?, 'running', ?, ?)", (turn_id, session_id, seq, message, model, now()))
        return seq

    def finish_turn(self, turn_id: str, *, status: str, answer_json: str | None = None,
                    answer_markdown: str | None = None, verification: Any = None, cost_usd: float = 0.0,
                    llm_calls: int = 0, draft_path: str | None = None) -> None:
        self._exec("UPDATE turns SET status = ?, answer_json = ?, answer_markdown = ?, verification = ?, "
                   "cost_usd = ?, llm_calls = ?, draft_path = ?, finished_at = ? WHERE id = ?",
                   (status, answer_json, answer_markdown, json.dumps(verification, default=str), cost_usd,
                    llm_calls, draft_path, now(), turn_id))

    def turns(self, session_id: str) -> list[dict[str, Any]]:
        return [dict(r) for r in self._all("SELECT * FROM turns WHERE session_id = ? ORDER BY seq", (session_id,))]

    # ---- events and usage ----------------------------------------------------------------------
    def add_event(self, session_id: str, turn_id: str, seq: int, event: dict[str, Any]) -> None:
        self._exec("INSERT INTO events (session_id, turn_id, seq, ts, event) VALUES (?, ?, ?, ?, ?)",
                   (session_id, turn_id, seq, now(), json.dumps(event, default=str)))

    def events(self, session_id: str) -> list[dict[str, Any]]:
        rows = self._all("SELECT turn_id, seq, ts, event FROM events WHERE session_id = ? ORDER BY rowid",
                         (session_id,))
        return [{"turn_id": r["turn_id"], "seq": r["seq"], "ts": r["ts"], **json.loads(r["event"])} for r in rows]

    def record_usage(self, session_id: str, turn_id: str, usage: dict[str, Any]) -> None:
        self._exec("INSERT INTO usage (session_id, turn_id, ts, model, status, cost_usd, latency_s) "
                   "VALUES (?, ?, ?, ?, ?, ?, ?)",
                   (session_id, turn_id, now(), usage.get("model"), usage.get("status"), usage.get("cost_usd"),
                    usage.get("latency_s")))

    def session_spend(self, session_id: str) -> float:
        row = self._one("SELECT COALESCE(SUM(cost_usd), 0) AS s FROM usage WHERE session_id = ?", (session_id,))
        return float(row["s"])

