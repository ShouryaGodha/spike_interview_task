"""Turn a verified Answer into Markdown. All figures and tables are printed from the evidence ledger."""

from __future__ import annotations

import json
import re
from typing import Any

from app.answer import Answer
from app.evidence import EVIDENCE_RE, FACT_RE, Evidence, Ledger, compress_ids

LABELS = {"supported": "Supported", "ruled_out": "Ruled out", "cannot_be_determined": "Cannot be determined"}


def substitute(text: str, ledger: Ledger, used: list[str] | None = None, *, cite: bool = True) -> str:
    """Replace [[F#]] with the tool-computed value; add the evidence citation if the text lacks it."""
    cited = set(EVIDENCE_RE.findall(text))
    missing: list[str] = []

    def rep(m: re.Match) -> str:
        f = ledger.facts.get(m.group(1))
        if f is None:
            return "[unverified figure removed]"
        if used is not None and f.id not in used:
            used.append(f.id)
        if f.evidence_id not in cited and f.evidence_id not in missing:
            missing.append(f.evidence_id)
        return f"**{f.display}**"

    out = FACT_RE.sub(rep, text)
    if cite and missing:
        out = out.rstrip() + " " + "".join(f"[{e}]" for e in missing)
    if cite:
        # Figures from a window other than the default A/B weeks carry their period, so every finding says
        # what it compares (e.g. the days before and after one change).
        windows = []
        for fid in dict.fromkeys(FACT_RE.findall(text)):
            f = ledger.facts.get(fid)
            ev = ledger.evidence.get(f.evidence_id) if f else None
            if ev and ev.periods and f"{ev.id}: {ev.periods}" not in windows:
                windows.append(f"{ev.id}: {ev.periods}")
        if windows:
            out = out.rstrip() + " _(" + "; ".join(windows) + ")_"
    return out


def _cell(c: Any, ledger: Ledger) -> str:
    if isinstance(c, dict) and "f" in c:
        f = ledger.facts.get(c["f"])
        return f.display if f else "?"
    return str(c).replace("|", "/")


def render_table(tbl: dict[str, Any], ledger: Ledger) -> str:
    head = "| " + " | ".join(tbl["columns"]) + " |\n|" + "---|" * len(tbl["columns"]) + "\n"
    body = "\n".join("| " + " | ".join(_cell(c, ledger) for c in row) + " |" for row in tbl["rows"])
    return f"**{tbl['title']}**\n\n{head}{body}\n"


def _periods(evs: list[Evidence]) -> list[str]:
    out = []
    for ev in evs:
        m = re.search(r"A = (\d{4}-\d{2}-\d{2} to \d{4}-\d{2}-\d{2}), B = (\d{4}-\d{2}-\d{2} to \d{4}-\d{2}-\d{2})", ev.filters)
        if m:
            s = f"current period B = {m.group(2)}, compared with A = {m.group(1)}"
            if s not in out:
                out.append(s)
    return out


def render_sources(ledger: Ledger, evidence_ids: list[str], facts_used: list[str]) -> str:
    lines = ["### Sources", ""]
    for eid in evidence_ids:
        ev = ledger.evidence.get(eid)
        if ev is None:
            continue
        params = json.dumps({k: v for k, v in ev.params.items()}, default=str)
        lines.append(f"- **[{ev.id}]** `{ev.tool}` ({ev.kind}) · params `{params}`")
        if ev.filters:
            lines.append(f"  - Filters: {ev.filters}")
        for k, ids in ev.source_ids.items():
            lines.append(f"  - Source {k}: {compress_ids(ids)}")
        if ev.calculation:
            lines.append(f"  - Calculation: {ev.calculation}")
        for n in ev.notes:
            lines.append(f"  - Note: {n}")
        if ev.sql:
            more = len(ev.sql) - 1
            sql = ev.sql[0] + (f"\n-- +{more} more quer{'y' if more == 1 else 'ies'} of the same form (other "
                               f"period / group); all SQL: GET /sessions/{ledger.session_id}/evidence/{ev.id}?client_id=<client>"
                               if more else "")
            lines.append(f"  <details><summary>Query</summary>\n\n```sql\n{sql}\n```\n</details>")
    if facts_used:
        lines += ["", "**Figures used** (each computed by the tool named in its evidence record)", "",
                  "| Figure | Value | What it is | Evidence |", "|---|---|---|---|"]
        for fid in facts_used:
            f = ledger.facts.get(fid)
            if f:
                lines.append(f"| {f.id} | {f.display} | {f.label.replace('|', '/')} | {f.evidence_id} |")
    return "\n".join(lines) + "\n"


def _attribution_ids(answer: Answer, ledger: Ledger) -> list[str]:
    """attribute_causes evidence behind the causes' contributions (shown even if not listed)."""
    out: list[str] = []
    for c in answer.causes:
        for fid in FACT_RE.findall(c.contribution):
            f = ledger.facts.get(fid)
            ev = ledger.evidence.get(f.evidence_id) if f else None
            if ev and ev.tool == "attribute_causes" and ev.id not in out:
                out.append(ev.id)
    return out


def _flag_lines(answer: Answer, ledger: Ledger, turn_evidence_ids: set[str], tables: list[str]) -> tuple[list[str], set[str]]:
    cited_ids = set(EVIDENCE_RE.findall(" ".join(t for _, t in answer.text_fields())))
    cited_ids |= {e for c in answer.causes for e in c.evidence_ids} | set(tables)
    lines, seen = [], set()
    for eid in sorted(turn_evidence_ids | cited_ids, key=lambda x: (x[0], int(x[1:]))):
        ev = ledger.evidence.get(eid)
        for fl in (ev.flags if ev else []):
            key = fl["code"] + fl["message"]
            if key not in seen:
                seen.add(key)
                lines.append(f"- `{fl['code']}` ({fl['severity']}, raised by code in [{eid}]): {fl['message']}")
    return lines, cited_ids


def render_answer(answer: Answer, ledger: Ledger, meta: dict[str, Any], *, turn_evidence_ids: set[str],
                  verification_note: str = "") -> str:
    used: list[str] = []
    parts: list[str] = []
    brief = answer.detail == "brief"
    parts.append(f"## {substitute(answer.headline, ledger, used)}\n")
    parts.append(f"_Client: {meta.get('client_name')} ({meta.get('client_id')}) · Google Ads "
                 f"{meta.get('google_ads_customer_id')} · GA4 {meta.get('ga4_property')} · currency "
                 f"{meta.get('currency')}_\n")
    for p in answer.findings:
        parts.append(substitute(p, ledger, used) + "\n")

    if answer.causes and brief:
        parts += [f"- **{LABELS[c.label]} — {substitute(c.cause, ledger, used, cite=False)}:** "
                  f"{substitute(c.evidence, ledger, used)}" for c in answer.causes]
        parts.append("")
    elif answer.causes:
        parts.append("### Suspected causes\n")
        parts.append("| Suspected cause | Label | Contribution | Evidence |\n|---|---|---|---|")
        for c in answer.causes:
            parts.append(f"| {substitute(c.cause, ledger, used, cite=False)} | **{LABELS[c.label]}** | "
                         f"{substitute(c.contribution, ledger, used, cite=False) or '—'} | "
                         f"{', '.join(c.evidence_ids)} |")
        parts.append("")
        for c in answer.causes:
            parts.append(f"- **{LABELS[c.label]} — {substitute(c.cause, ledger, used, cite=False)}:** "
                         f"{substitute(c.evidence, ledger, used)}")
        parts.append("")

    tables = _attribution_ids(answer, ledger)
    tables += [e for e in answer.contribution_tables if e in ledger.evidence and e not in tables]
    if tables and not brief:
        parts.append("### How the change breaks down\n")
        for eid in tables:
            ev = ledger.evidence[eid]
            for tbl in ev.tables:
                parts.append(render_table(tbl, ledger))
            parts.append(f"_[{eid}] {ev.calculation}_\n")

    # Flags raised by code in this turn (or in cited evidence) are always shown, even if the model
    # did not mention them, and even in a brief answer.
    flag_lines, cited_ids = _flag_lines(answer, ledger, turn_evidence_ids, tables)
    if brief:
        flag_lines = [f for f in flag_lines if "(high," in f]
    if answer.gaps_and_assumptions or flag_lines:
        parts.append("### Gaps, assumptions and data-quality flags\n")
        parts += [f"- {substitute(g, ledger, used)}" for g in answer.gaps_and_assumptions]
        parts += flag_lines
        parts.append("")

    if answer.client_message and not brief:
        parts.append("### What to tell the client\n")
        parts.append("> " + substitute(answer.client_message, ledger, used, cite=False).replace("\n", "\n> ") + "\n")

    if answer.public_context and not brief:
        parts.append("### Public context (web search — not the client's data)\n")
        for p in answer.public_context:
            urls = []
            for w in p.evidence_ids:
                ev = ledger.evidence.get(w)
                urls += ev.source_ids.get("url", [])[:3] if ev else []
            parts.append(f"- {p.summary} — _{p.relevance}_ [{', '.join(p.evidence_ids)}] "
                         + " ".join(f"<{u}>" for u in urls))
        parts.append("")

    periods = _periods([ledger.evidence[e] for e in cited_ids | {ledger.facts[f].evidence_id for f in used}
                        if e in ledger.evidence])
    if periods:
        parts.append("_Comparison periods: " + "; ".join(periods) + "._\n")
    evidence_order = []
    for f in used:
        e = ledger.facts[f].evidence_id
        if e not in evidence_order:
            evidence_order.append(e)
    for e in sorted(cited_ids, key=lambda x: (x[0], int(x[1:]))):
        if e not in evidence_order and e in ledger.evidence:
            evidence_order.append(e)
    parts.append(render_sources(ledger, evidence_order, used))
    if verification_note:
        parts.append(f"\n_{verification_note}_\n")
    return "\n".join(parts)


def render_draft(answer: Answer, ledger: Ledger, meta: dict[str, Any]) -> str:
    """A short, reviewer-ready client report draft: summary, labelled causes, the by-cause table, the client
    message and a compact source list (tool, filters, source row IDs). Full SQL stays in the session."""
    used: list[str] = []
    parts = [f"## Summary\n\n{substitute(answer.headline, ledger, used)}\n"]
    parts += [f"- {substitute(p, ledger, used)}" for p in answer.findings]
    parts.append("")
    if answer.causes:
        parts.append("## Causes\n\n| Cause | Label | Contribution |\n|---|---|---|")
        parts += [f"| {substitute(c.cause, ledger, used, cite=False)} | **{LABELS[c.label]}** | "
                  f"{substitute(c.contribution, ledger, used, cite=False) or '—'} |" for c in answer.causes]
        parts.append("")
    for eid in _attribution_ids(answer, ledger)[:1]:
        for tbl in ledger.evidence[eid].tables:
            parts.append(render_table(tbl, ledger))
    flags, cited_ids = _flag_lines(answer, ledger, set(), [])
    high = [f for f in flags if "(high," in f]
    if answer.gaps_and_assumptions or high:
        parts.append("## Caveats\n")
        parts += [f"- {substitute(g, ledger, used)}" for g in answer.gaps_and_assumptions] + high
        parts.append("")
    if answer.public_context:
        parts.append("## Public context (web search, not the client's data)\n")
        parts += [f"- {p.summary} [{', '.join(p.evidence_ids)}]" for p in answer.public_context]
        parts.append("")
    if answer.client_message:
        parts.append("## Message to the client\n")
        parts.append("> " + substitute(answer.client_message, ledger, used, cite=False).replace("\n", "\n> ") + "\n")
    order: list[str] = []
    for f in used:
        e = ledger.facts[f].evidence_id
        if e not in order:
            order.append(e)
    cited_ids |= {w for p in answer.public_context for w in p.evidence_ids}
    order += [e for e in sorted(cited_ids, key=lambda x: (x[0], int(x[1:]))) if e not in order and e in ledger.evidence]
    parts.append("## Sources\n")
    for eid in order:
        ev = ledger.evidence[eid]
        ids = "; ".join(f"{k}: {compress_ids(v, limit=2)}" for k, v in ev.source_ids.items())
        scope = "; ".join(ev.filters.split("; ")[:2]) if ev.filters else "n/a"
        scope = scope if len(scope) <= 140 else scope[:137] + "..."
        parts.append(f"- **[{eid}]** `{ev.tool}` · {scope}" + (f" · rows {ids}" if ids else ""))
    parts.append(f"\n_Figures used: {len(used)}, each printed from a tool result. Every query, every source row ID "
                 "and every figure behind this draft are in the `.evidence.json` file saved next to it._\n")
    return "\n".join(parts)


def render_evidence_pack(ledger: Ledger, meta: dict[str, Any], evidence_ids: list[str], reason: str) -> str:
    """Fallback when the narrative cannot be verified: show only code-generated evidence."""
    parts = [f"## Evidence pack for {meta.get('client_name')} (narrative withheld)\n",
             f"_The written explanation failed verification ({reason}), so only figures computed by the tools "
             "are shown. Please ask again or review the evidence below._\n"]
    for eid in evidence_ids:
        ev = ledger.evidence.get(eid)
        if ev is None:
            continue
        for tbl in ev.tables[:2]:
            parts.append(render_table(tbl, ledger))
        for fl in ev.flags:
            parts.append(f"- `{fl['code']}` [{eid}]: {fl['message']}")
    parts.append(render_sources(ledger, evidence_ids, []))
    return "\n".join(parts)
