"""Ad-hoc SQL for questions the pre-built tools do not cover.

The SQL runs in the session client's locked DuckDB sandbox (app/data/sandbox.py): one SELECT only, no
file/network/extension access, time and row limits. Results must carry row lineage so every figure
stays traceable to source rows.
"""

from __future__ import annotations

import re
from datetime import date, datetime
from decimal import Decimal
from typing import Any

from app.data.sandbox import SqlRejected
from app.evidence import compress_ids
from app.guard import PermissionDenied
from app.tools.context import ToolContext, evidence_header

LINEAGE_RE = re.compile(r"(row_id|change_event_id)", re.IGNORECASE)
MAX_FACT_ROWS = 60
MAX_TEXT = 200  # characters per text cell returned to the model


def _cell_unit(value: Any) -> tuple[str, int | None]:
    if isinstance(value, bool):
        return "count", 0
    if isinstance(value, int):
        return "count", 0
    v = abs(Decimal(str(value)))
    return "decimal", (4 if v < 1 else 2)


def run_sql(ctx: ToolContext, client_id: str, sql: str, purpose: str = "") -> dict[str, Any]:
    params = {"client_id": client_id, "sql": sql, "purpose": purpose}
    # The sandbox holds only the session client's rows, so SQL text naming another client (e.g. a competitor
    # keyword) is harmless: it can only ever read this client's data.
    try:
        ctx.check(client_id, "run_sql")
    except PermissionDenied as exc:
        return ctx.refusal(exc, params)
    try:
        res = ctx.db.run_untrusted(sql, timeout_s=ctx.settings.sql_timeout_s, max_rows=ctx.settings.sql_max_rows)
    except SqlRejected as exc:
        return {"status": "SQL_REJECTED", "error": str(exc),
                "schema": ctx.db.schema_description(),
                "hint": "One SELECT over the tables above. The database holds only this client's data."}
    lineage_cols = [c for c in res.columns if LINEAGE_RE.search(c)]
    if not lineage_cols:
        return {"status": "SQL_REJECTED",
                "error": "Results must be traceable: include row lineage, e.g. `list(row_id) AS row_ids` for "
                         "aggregates or `row_id` for row-level results (change_event_id for change history)."}
    source: dict[str, list[str]] = {}
    for row in res.dicts():
        for c in lineage_cols:
            v = row[c]
            vals = v if isinstance(v, list) else [v]
            source.setdefault(f"sql.{c}", []).extend(str(x) for x in vals if x is not None)
    # Lineage must point at real rows of this client's data, not IDs typed into the query.
    unknown = sorted({i for ids in source.values() for i in ids} - ctx.db.lineage_ids)
    if unknown or (res.rows and not any(source.values())):
        return {"status": "SQL_REJECTED",
                "error": "Lineage columns must contain row_id / change_event_id values from the tables"
                         + (f"; not found in this client's data: {', '.join(unknown[:5])}" if unknown else
                            "; the result has no lineage IDs")}
    ev = ctx.ledger.new_evidence(
        "run_sql", params, filters="agent-written SELECT in the client's locked sandbox (see SQL)",
        sql=[sql.strip()], calculation=f"Values exactly as returned by the query. Purpose: {purpose or 'n/a'}",
        source_ids={k: sorted(set(v)) for k, v in source.items()}, row_count=len(res.rows),
    )
    rows_out = []
    for i, row in enumerate(res.dicts()):
        key = next((str(v) for c, v in row.items() if isinstance(v, str) and c not in lineage_cols), f"row {i + 1}")
        out_row = {}
        for c, v in row.items():
            if c in lineage_cols:
                vals = v if isinstance(v, list) else [v]
                out_row[c] = compress_ids([str(x) for x in vals if x is not None], limit=3)
            elif isinstance(v, (int, float, Decimal)) and not isinstance(v, bool) and i < MAX_FACT_ROWS:
                unit, dp = _cell_unit(v)
                f = ctx.ledger.fact(ev, f"run_sql {ev.id} · {key} · {c}", Decimal(str(v)), unit, dp=dp)
                out_row[c] = f.model_view()
            elif isinstance(v, (date, datetime)):
                out_row[c] = v.isoformat()
                ev.strings.append(v.isoformat())
            else:
                if isinstance(v, str) and len(v) > MAX_TEXT:
                    v = v[:MAX_TEXT] + "…"
                out_row[c] = v if not isinstance(v, (float, Decimal)) else str(v)
        rows_out.append(out_row)
    out = evidence_header(ev) | {"columns": res.columns, "rows": rows_out}
    if res.truncated:
        out["note"] = f"Result truncated to {ctx.settings.sql_max_rows} rows; aggregate further."
    if len(res.rows) > MAX_FACT_ROWS:
        out["note"] = (out.get("note", "") + f" Only the first {MAX_FACT_ROWS} rows have citable fact handles.").strip()
    return out
