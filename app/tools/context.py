"""Shared plumbing for tools: session context, permission check, period parsing, fact tables."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from typing import Any, Callable

from app.config import Settings
from app.data.sandbox import ClientDB, ClientDBRegistry
from app.evidence import Evidence, Fact, Ledger
from app.guard import PermissionDenied, authorize
from app.tools.calc import Period, default_periods


class ToolInputError(Exception):
    """Bad arguments from the model (e.g. a date outside the data range). Returned as an error."""


@dataclass
class ToolContext:
    session_id: str
    client_id: str  # from the server-side session record, never from the model
    registry: ClientDBRegistry
    ledger: Ledger
    settings: Settings
    emit: Callable[[dict[str, Any]], None] | None = None
    _db: ClientDB | None = field(default=None, repr=False)

    @property
    def db(self) -> ClientDB:
        if self._db is None:
            self._db = self.registry.get(self.client_id)
        return self._db

    @property
    def meta(self) -> dict[str, Any]:
        return self.db.meta

    @property
    def data_start(self) -> date:
        return date.fromisoformat(str(self.meta["data_start"])[:10])

    @property
    def data_end(self) -> date:
        return date.fromisoformat(str(self.meta["data_end"])[:10])

    def check(self, requested_client_id: object, tool: str) -> None:
        authorize(
            self.client_id, requested_client_id, tool=tool, session_id=self.session_id,
            audit_path=self.settings.audit_log,
        )

    def refusal(self, exc: PermissionDenied, params: dict[str, Any]) -> dict[str, Any]:
        ev = self.ledger.new_evidence(
            exc.tool, params, kind="refusal",
            notes=[f"Refused in code: session is bound to client {self.client_id!r}; "
                   f"requested {exc.requested!r}. No data was read."],
        )
        return {
            "status": "PERMISSION_DENIED",
            "evidence_id": ev.id,
            "message": (
                f"Refused: this chat session is bound to client '{self.client_id}'. The tool did not "
                f"read any data for '{exc.requested}'. Tell the user this request is outside the "
                "session's permissions; do not guess or describe the other client's data."
            ),
        }

    # ---- periods -------------------------------------------------------------------------------
    def periods(
        self,
        start_date: str | None,
        end_date: str | None,
        compare_start_date: str | None = None,
        compare_end_date: str | None = None,
    ) -> tuple[Period, Period]:
        """Return (comparison period A, current period B). Defaults to the week before last vs last week."""
        prior, last = default_periods(self.data_end)
        if start_date or end_date:
            if not (start_date and end_date):
                raise ToolInputError("give both start_date and end_date (YYYY-MM-DD)")
            last = Period(self._parse(start_date), self._parse(end_date))
            if compare_start_date and compare_end_date:
                prior = Period(self._parse(compare_start_date), self._parse(compare_end_date))
            else:
                from datetime import timedelta

                prior = Period(last.start - timedelta(days=last.days), last.start - timedelta(days=1))
        elif compare_start_date or compare_end_date:
            raise ToolInputError("compare dates need start_date and end_date as well")
        for p in (prior, last):
            if p.start > p.end:
                raise ToolInputError(f"period {p.label()} starts after it ends")
            if p.start < self.data_start or p.end > self.data_end:
                raise ToolInputError(
                    f"period {p.label()} is outside the data range {self.data_start} to {self.data_end}"
                )
        return prior, last

    def _parse(self, s: str) -> date:
        try:
            return date.fromisoformat(str(s)[:10])
        except ValueError as exc:
            raise ToolInputError(f"bad date {s!r}; use YYYY-MM-DD") from exc


class FactTable:
    """A table whose numeric cells are facts. The model sees 'value [F#]'; the renderer sees the value."""

    def __init__(self, ledger: Ledger, ev: Evidence, title: str, columns: list[str]) -> None:
        self.ledger, self.ev, self.title, self.columns = ledger, ev, title, columns
        self.rows: list[list[str | Fact]] = []

    def fact(self, label: str, value: Decimal | None, unit: str, **kw: Any) -> Fact:
        return self.ledger.fact(self.ev, label, value, unit, **kw)

    def add(self, cells: list[str | Fact]) -> None:
        self.rows.append(cells)

    def finish(self) -> dict[str, Any]:
        stored = {
            "title": self.title,
            "columns": self.columns,
            "rows": [[{"f": c.id} if isinstance(c, Fact) else c for c in r] for r in self.rows],
        }
        self.ev.tables.append(stored)
        return {
            "title": self.title,
            "columns": self.columns,
            "rows": [[c.model_view() if isinstance(c, Fact) else c for c in r] for r in self.rows],
        }


def flag(ev: Evidence, code: str, message: str, severity: str = "high", **details: Any) -> dict[str, Any]:
    """A data-quality flag. `details` holds structured fields (e.g. change-event IDs) for rules in code,
    so no rule depends on the wording of the message."""
    f = {"code": code, "severity": severity, "message": message, **details}
    if f not in ev.flags:
        ev.flags.append(f)
    return f


def evidence_header(ev: Evidence) -> dict[str, Any]:
    return {
        "evidence_id": ev.id,
        "tool": ev.tool,
        "filters": ev.filters,
        "source_rows": {k: len(v) for k, v in ev.source_ids.items()},
    }
