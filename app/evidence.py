"""Evidence records and fact handles.

Every tool call creates an Evidence record (E1, E2, ... for client data; W1, W2, ... for public web
results) with the tool, parameters, filters, SQL and source row IDs. Every figure a tool produces is a
Fact (F1, F2, ...) whose value was computed in code. The model refers to figures only by handle, e.g.
[[F12]], and the renderer prints the value, so figures in the answer always match tool output.
"""

from __future__ import annotations

import re
import threading
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from decimal import ROUND_HALF_UP, Decimal
from typing import Any

CURRENCY_SYMBOLS = {"USD": "$", "EUR": "€", "GBP": "£", "AUD": "A$", "CAD": "C$", "INR": "₹", "JPY": "¥"}

# unit -> decimal places shown
UNIT_DP = {"currency": 2, "count": 0, "decimal": 2, "percent": 1, "pp": 1, "ratio": 2, "days": 0}


def quantize(value: Decimal, dp: int) -> Decimal:
    return value.quantize(Decimal(1).scaleb(-dp), rounding=ROUND_HALF_UP)


def format_value(value: Decimal | None, unit: str, currency: str = "USD", *, signed: bool = False,
                 dp: int | None = None) -> str:
    if value is None:
        return "n/a"
    dp = UNIT_DP.get(unit, 2) if dp is None else dp
    q = quantize(Decimal(value), dp)
    sign = ""
    if q < 0:
        sign = "-"
    elif signed and q > 0:
        sign = "+"
    body = f"{abs(q):,.{dp}f}"
    if unit == "currency":
        sym = CURRENCY_SYMBOLS.get(currency)
        return f"{sign}{sym}{body}" if sym else f"{sign}{body} {currency}"
    if unit == "percent":
        return f"{sign}{body}%"
    if unit == "pp":
        return f"{sign}{body} pp"
    if unit == "days":
        return f"{sign}{body} days"
    return f"{sign}{body}"


@dataclass
class Fact:
    id: str
    label: str  # what the number is: entity · metric · period
    value: str | None  # displayed value, rounded once in code (string to keep it exact)
    exact: str | None  # unrounded value, for traceability
    unit: str
    display: str  # formatted for the reader, e.g. "$17.79"
    evidence_id: str

    def model_view(self) -> str:
        return f"{self.display} [{self.id}]"


@dataclass
class Evidence:
    id: str
    kind: str  # data | web | refusal | error
    tool: str
    params: dict[str, Any]
    filters: str = ""
    sql: list[str] = field(default_factory=list)
    calculation: str = ""
    source_ids: dict[str, list[str]] = field(default_factory=dict)  # e.g. {"ads_campaign_daily.row_id": [...]}
    row_count: int = 0
    flags: list[dict[str, str]] = field(default_factory=list)  # {"code", "message"}
    tables: list[dict[str, Any]] = field(default_factory=list)  # {"title", "columns", "rows"}; cells str|fact id
    notes: list[str] = field(default_factory=list)
    strings: list[str] = field(default_factory=list)  # verbatim text values (names, IDs, change values)
    periods: str = ""  # comparison window when it is not the default A/B weeks, e.g. a before/after window
    data: dict[str, Any] = field(default_factory=dict)  # structured payload for code (never shown to the model)
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat(timespec="seconds"))


FACT_RE = re.compile(r"\[\[(F\d+)\]\]")
EVIDENCE_RE = re.compile(r"\[((?:E|W)\d+)\]")


class Ledger:
    """Session-scoped store of evidence and facts. IDs are unique within a session."""

    def __init__(self, session_id: str, currency: str = "USD") -> None:
        self.session_id = session_id
        self.currency = currency
        self.evidence: dict[str, Evidence] = {}
        self.facts: dict[str, Fact] = {}
        self._n = {"E": 0, "W": 0, "F": 0}
        self._lock = threading.RLock()

    # ---- creation ------------------------------------------------------------------------------
    def new_evidence(self, tool: str, params: dict[str, Any], *, kind: str = "data", **kw: Any) -> Evidence:
        prefix = "W" if kind == "web" else "E"
        with self._lock:
            self._n[prefix] += 1
            ev = Evidence(id=f"{prefix}{self._n[prefix]}", kind=kind, tool=tool, params=params, **kw)
            self.evidence[ev.id] = ev
            return ev

    def fact(self, ev: Evidence, label: str, value: Decimal | None, unit: str, *, signed: bool = False,
             dp: int | None = None) -> Fact:
        with self._lock:
            self._n["F"] += 1
            dp_used = UNIT_DP.get(unit, 2) if dp is None else dp
            rounded = None if value is None else quantize(Decimal(value), dp_used)
            f = Fact(
                id=f"F{self._n['F']}",
                label=label,
                value=None if rounded is None else str(rounded),
                exact=None if value is None else str(value),
                unit=unit,
                display=format_value(value, unit, self.currency, signed=signed, dp=dp),
                evidence_id=ev.id,
            )
            self.facts[f.id] = f
            return f

    # ---- lookup --------------------------------------------------------------------------------
    def verbatim_strings(self, kinds: set[str] | None = None, tools: set[str] | None = None,
                         exclude_tools: set[str] | None = None) -> set[str]:
        """Text values recorded by tools (names, IDs, change values), optionally filtered by evidence kind
        (data / web) and tool."""
        out: set[str] = set()
        for ev in self.evidence.values():
            if kinds is not None and ev.kind not in kinds:
                continue
            if (tools is not None and ev.tool not in tools) or (exclude_tools and ev.tool in exclude_tools):
                continue
            out.update(s for s in ev.strings if s)
        return out

    # ---- persistence ---------------------------------------------------------------------------
    def to_dict(self) -> dict[str, Any]:
        with self._lock:
            return {
                "session_id": self.session_id,
                "currency": self.currency,
                "counters": dict(self._n),
                "evidence": [asdict(e) for e in self.evidence.values()],
                "facts": [asdict(f) for f in self.facts.values()],
            }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Ledger":
        led = cls(data["session_id"], data.get("currency", "USD"))
        led._n.update(data.get("counters", {}))
        for e in data.get("evidence", []):
            led.evidence[e["id"]] = Evidence(**e)
        for f in data.get("facts", []):
            led.facts[f["id"]] = Fact(**f)
        return led


def compress_ids(ids: list[str], limit: int = 6) -> str:
    """Render row IDs compactly: 'acme-adscamp-000337..000340, acme-adscamp-000401 (+N more)'."""
    if not ids:
        return "none"
    parsed: list[tuple[str, int, int, str]] = []
    other: list[str] = []
    for i in sorted(set(ids)):
        m = re.match(r"^(.*?)(\d+)$", i)
        if m:
            parsed.append((m.group(1), int(m.group(2)), len(m.group(2)), i))
        else:
            other.append(i)
    runs: list[str] = []
    parsed.sort()
    start = prev = None
    for item in parsed:
        if prev is not None and item[0] == prev[0] and item[1] == prev[1] + 1:
            prev = item
            continue
        if start is not None:
            runs.append(start[3] if start is prev else f"{start[3]}..{str(prev[1]).zfill(prev[2])}")
        start = prev = item
    if start is not None:
        runs.append(start[3] if start is prev else f"{start[3]}..{str(prev[1]).zfill(prev[2])}")
    runs += other
    shown = ", ".join(runs[:limit])
    if len(runs) > limit:
        shown += f" (+{len(runs) - limit} more ranges)"
    return f"{shown} — {len(set(ids))} IDs"
