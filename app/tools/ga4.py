"""GA4 tools: sessions, key events and revenue by source/medium and landing page, with paid/organic split."""

from __future__ import annotations

from decimal import Decimal
from typing import Any

from app.data.sandbox import ClientDB
from app.guard import PermissionDenied
from app.tools.ads import add_change_cells, display_sql
from app.tools.calc import Period, div
from app.tools.context import FactTable, ToolContext, ToolInputError, evidence_header, flag

PAID_MEDIUMS = ("cpc", "ppc", "paid", "paidsearch", "paid_search", "paid_social", "paidsocial", "display",
                "cpm", "cpv", "cpa", "banner", "retargeting")
NON_PAID_MEDIUMS = ("organic", "none", "(none)", "referral", "email", "social", "organic_social", "sms",
                    "push", "newsletter")

# Traffic class, derived in SQL so the shown query states the exact rule.
TRAFFIC_CLASS_SQL = (
    "CASE WHEN lower(session_source) = 'google' AND lower(session_medium) IN ('cpc','ppc','paid','paidsearch',"
    "'paid_search') THEN 'google_ads_paid' "
    f"WHEN lower(session_medium) IN ({', '.join(repr(m) for m in PAID_MEDIUMS)}) THEN 'other_paid' "
    f"WHEN lower(session_medium) IN ({', '.join(repr(m) for m in NON_PAID_MEDIUMS)}) THEN 'non_paid' "
    "ELSE 'unclassified' END"
)
# Channel within non-paid traffic. The non-paid total mixes very different things (an email send, direct
# visits, organic search), so it is never read as one "demand" signal: organic search is the demand proxy.
CHANNEL_SQL = (
    f"CASE WHEN ({TRAFFIC_CLASS_SQL}) <> 'non_paid' THEN ({TRAFFIC_CLASS_SQL}) "
    "WHEN lower(session_medium) = 'organic' THEN 'organic_search' "
    "WHEN lower(session_medium) IN ('none', '(none)') OR lower(session_source) = '(direct)' THEN 'direct' "
    "WHEN lower(session_medium) IN ('email', 'newsletter') THEN 'email' "
    "WHEN lower(session_medium) = 'referral' THEN 'referral' "
    "ELSE 'other_non_paid' END"
)
NON_PAID_CHANNELS = ("organic_search", "direct", "email", "referral", "other_non_paid")
TRAFFIC_CLASS_RULE = (
    "google_ads_paid = source 'google' with medium cpc/ppc/paid; other_paid = other paid mediums "
    "(e.g. bing/cpc, paid_social, display); non_paid = organic, (direct)/none, referral, email, social; "
    "anything else = unclassified; non_paid is split into channels organic_search (medium organic), direct, "
    "email, referral and other_non_paid"
)

GA4_METRICS = {
    "sessions": "count", "total_users": "count", "engaged_sessions": "count",
    "key_event_conversions": "decimal", "purchase_revenue": "currency",
    "conversion_rate": "percent", "revenue_per_session": "currency",
}
DEFAULT_GA4_METRICS = ["sessions", "key_event_conversions", "conversion_rate", "purchase_revenue"]

GROUPS = {
    "source_medium": ["source_medium"],
    "traffic_class": ["traffic_class"],
    "channel": ["channel"],
    "day": ["date"],
    "landing_page": ["landing_page"],
    "source_medium_landing_page": ["source_medium", "landing_page"],
    "traffic_class_landing_page": ["traffic_class", "landing_page"],
    "total": [],
}


def ga4_derived(agg: dict[str, Any] | None, metric: str) -> Decimal | None:
    if agg is None:
        return None
    if metric in ("sessions", "total_users", "engaged_sessions", "key_event_conversions", "purchase_revenue"):
        return Decimal(agg.get(metric) or 0)
    if metric == "conversion_rate":
        v = div(agg.get("key_event_conversions"), agg.get("sessions"))
        return None if v is None else v * 100
    if metric == "revenue_per_session":
        return div(agg.get("purchase_revenue"), agg.get("sessions"))
    raise ToolInputError(f"unknown metric {metric!r}; choose from {sorted(GA4_METRICS)}")


def aggregate_ga4(
    db: ClientDB, table: str, period: Period, group_cols: list[str], where: str, where_params: list[Any],
) -> tuple[dict[tuple, dict[str, Any]], str]:
    inner = f"""SELECT *, session_source || ' / ' || session_medium AS source_medium,
                       {TRAFFIC_CLASS_SQL} AS traffic_class, {CHANNEL_SQL} AS channel FROM {table}"""
    sel = ", ".join(f'"{c}"' for c in group_cols)
    sql = f"""
        SELECT {sel + ',' if sel else ''}
          sum(sessions) AS sessions, sum(total_users) AS total_users, sum(engaged_sessions) AS engaged_sessions,
          sum(key_event_conversions) AS key_event_conversions, sum(purchase_revenue) AS purchase_revenue,
          count(*) AS n_rows, count(DISTINCT date) AS n_days, list(row_id ORDER BY row_id) AS row_ids
        FROM ({inner}) t
        WHERE date BETWEEN ? AND ? {where}
        {'GROUP BY ' + sel if sel else ''} {'ORDER BY ' + sel if sel else ''}"""
    params = [period.start, period.end, *where_params]
    out = {}
    for row in db.query(sql, params).dicts():
        if row["n_rows"]:
            out[tuple(str(row[c]) for c in group_cols) if group_cols else ("TOTAL",)] = row
    return out, display_sql(sql, params)


def ga4_filters(traffic_classes: list[str] | None, source_mediums: list[str] | None,
                landing_pages: list[str] | None) -> tuple[str, list[Any], str]:
    where, params, desc = [], [], []
    if traffic_classes:
        bad = set(traffic_classes) - {"google_ads_paid", "other_paid", "non_paid", "unclassified"}
        if bad:
            raise ToolInputError(f"unknown traffic_class {sorted(bad)}")
        where.append(f"traffic_class IN ({', '.join('?' for _ in traffic_classes)})")
        params += traffic_classes
        desc.append("traffic_class in [" + ", ".join(traffic_classes) + "]")
    if source_mediums:
        norm = [" / ".join(p.strip() for p in s.split("/")) for s in source_mediums]
        where.append(f"source_medium IN ({', '.join('?' for _ in norm)})")
        params += norm
        desc.append("source / medium in [" + ", ".join(norm) + "]")
    if landing_pages:
        where.append(f"landing_page IN ({', '.join('?' for _ in landing_pages)})")
        params += landing_pages
        desc.append("landing_page in [" + ", ".join(landing_pages) + "]")
    return (" AND " + " AND ".join(where)) if where else "", params, "; ".join(desc)


def ga4_comparison(
    ctx: ToolContext, *, tool: str, table: str, params: dict[str, Any], group_by: str, metrics: list[str],
    prior: Period, last: Period, where: str, where_params: list[Any], filter_desc: str, title: str,
    max_groups: int = 30,
) -> tuple[Any, dict[str, Any], dict]:
    if group_by not in GROUPS or (table == "ga4_source_medium" and "landing_page" in group_by):
        raise ToolInputError(f"group_by not available for {table}")
    for m in metrics:
        if m not in GA4_METRICS:
            raise ToolInputError(f"unknown metric {m!r}; choose from {sorted(GA4_METRICS)}")
    cols = GROUPS[group_by]
    a, sql_a = aggregate_ga4(ctx.db, table, prior, cols, where, where_params)
    b, sql_b = aggregate_ga4(ctx.db, table, last, cols, where, where_params)
    ta, _ = aggregate_ga4(ctx.db, table, prior, [], where, where_params)
    tb, _ = aggregate_ga4(ctx.db, table, last, [], where, where_params)
    ids = sorted({i for d in (a, b) for r in d.values() for i in r["row_ids"]})
    ev = ctx.ledger.new_evidence(
        tool, params,
        filters=(f"{table}; A = {prior.label()}, B = {last.label()}; "
                 f"{filter_desc or 'all traffic (paid and non-paid)'}; traffic classes: {TRAFFIC_CLASS_RULE}"),
        sql=[sql_a, sql_b],
        calculation="Sums per group in SQL; conversion_rate = key_event_conversions / sessions; "
                    "revenue_per_session = purchase_revenue / sessions (Python Decimal).",
        source_ids={f"{table}.row_id": ids}, row_count=len(ids),
    )
    keys = sorted(set(a) | set(b), key=lambda k: -float((b.get(k) or a.get(k))["sessions"] or 0))[:max_groups]
    t = FactTable(ctx.ledger, ev, title, [
        "group", "metric", f"A {prior.short()}", f"B {last.short()}", "change", "% change"])
    for name, ra, rb in [("TOTAL (filtered)", ta.get(("TOTAL",)), tb.get(("TOTAL",)))] + [
        (" / ".join(k) if group_by != "source_medium" else k[0], a.get(k), b.get(k)) for k in keys
    ]:
        for m in metrics:
            cells = add_change_cells(t, f"{name} · {m}", GA4_METRICS[m], ga4_derived(ra, m), ga4_derived(rb, m))
            t.add([name, m, *cells])
            ev.strings.append(name)
    out = evidence_header(ev) | {"period_A": prior.label(), "period_B": last.label(),
                                 "traffic_class_rule": TRAFFIC_CLASS_RULE, "table": t.finish()}
    if not where:
        flag(ev, "GA4_ALL_TRAFFIC", "GA4 totals include non-Google-Ads traffic (organic, direct, email, other "
             "paid); filter by traffic_class before comparing with Google Ads.", "info")
    return ev, out, {"a": a, "b": b, "ta": ta, "tb": tb}


def ga4_source_medium_metrics(
    ctx: ToolContext, client_id: str, start_date: str | None = None, end_date: str | None = None,
    compare_start_date: str | None = None, compare_end_date: str | None = None,
    group_by: str = "source_medium", traffic_classes: list[str] | None = None,
    source_mediums: list[str] | None = None, metrics: list[str] | None = None,
) -> dict[str, Any]:
    params = {k: v for k, v in locals().items() if k != "ctx" and v is not None}
    try:
        ctx.check(client_id, "ga4_source_medium_metrics")
    except PermissionDenied as exc:
        return ctx.refusal(exc, params)
    prior, last = ctx.periods(start_date, end_date, compare_start_date, compare_end_date)
    where, wp, desc = ga4_filters(traffic_classes, source_mediums, None)
    _, out, _ = ga4_comparison(
        ctx, tool="ga4_source_medium_metrics", table="ga4_source_medium", params=params, group_by=group_by,
        metrics=list(metrics or DEFAULT_GA4_METRICS), prior=prior, last=last, where=where, where_params=wp,
        filter_desc=desc, title=f"GA4 by {group_by}",
    )
    return out


def ga4_landing_page_metrics(
    ctx: ToolContext, client_id: str, start_date: str | None = None, end_date: str | None = None,
    compare_start_date: str | None = None, compare_end_date: str | None = None,
    group_by: str = "landing_page", traffic_classes: list[str] | None = None,
    source_mediums: list[str] | None = None, landing_pages: list[str] | None = None,
    metrics: list[str] | None = None,
) -> dict[str, Any]:
    params = {k: v for k, v in locals().items() if k != "ctx" and v is not None}
    try:
        ctx.check(client_id, "ga4_landing_page_metrics")
    except PermissionDenied as exc:
        return ctx.refusal(exc, params)
    prior, last = ctx.periods(start_date, end_date, compare_start_date, compare_end_date)
    where, wp, desc = ga4_filters(traffic_classes, source_mediums, landing_pages)
    _, out, _ = ga4_comparison(
        ctx, tool="ga4_landing_page_metrics", table="ga4_landing_page", params=params, group_by=group_by,
        metrics=list(metrics or DEFAULT_GA4_METRICS), prior=prior, last=last, where=where, where_params=wp,
        filter_desc=desc, title=f"GA4 landing pages by {group_by}",
    )
    return out
