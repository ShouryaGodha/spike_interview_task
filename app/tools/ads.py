"""Google Ads tools: campaign / keyword metrics and change history."""

from __future__ import annotations

import re
from datetime import datetime, timezone
from decimal import Decimal
from typing import Any
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from app.data.sandbox import ClientDB
from app.evidence import Evidence
from app.guard import PermissionDenied
from app.tools.calc import Period, div, pct_change, sub
from app.tools.context import FactTable, ToolContext, ToolInputError, evidence_header, flag

# metric -> (unit, how to compute from an aggregate dict)
METRIC_UNITS = {
    "impressions": "count", "clicks": "count", "cost": "currency", "conversions": "decimal",
    "conversions_value": "currency", "cost_per_conversion": "currency", "cpc": "currency",
    "conversion_rate": "percent", "ctr": "percent", "roas": "ratio",
    "search_impression_share": "percent", "search_budget_lost_impression_share": "percent",
    "search_rank_lost_impression_share": "percent",
}
DEFAULT_METRICS = ["cost", "conversions", "cost_per_conversion", "clicks", "cpc", "conversion_rate"]
SEARCH_SHARE_METRICS = ["search_impression_share", "search_budget_lost_impression_share"]

GROUPS_CAMPAIGN = {
    "campaign": ["campaign_name"],
    "device": ["device"],
    "campaign_type": ["campaign_type"],
    "campaign_device": ["campaign_name", "device"],
    "day": ["date"],
    "campaign_day": ["campaign_name", "date"],
    "total": [],
}
GROUPS_KEYWORD = {
    "keyword": ["campaign_name", "keyword", "match_type"],
    "keyword_device": ["campaign_name", "keyword", "match_type", "device"],
    "ad_group": ["campaign_name", "ad_group"],
}


def display_sql(sql: str, params: list[Any]) -> str:
    """Inline parameters so the shown query can be re-run as-is."""
    out, it = [], iter(params)
    for part in re.split(r"(\?)", sql):
        if part == "?":
            v = next(it)
            out.append("'" + str(v).replace("'", "''") + "'" if not isinstance(v, (int, float, Decimal)) else str(v))
        else:
            out.append(part)
    return re.sub(r"\s+", " ", "".join(out)).strip()


def _filters_sql(
    campaign_type: str | None, campaign_names: list[str] | None, devices: list[str] | None,
) -> tuple[str, list[Any], str]:
    where, params, desc = [], [], []
    if campaign_type:
        where.append("upper(campaign_type) = upper(?)")
        params.append(campaign_type)
        desc.append(f"campaign_type = {campaign_type.upper()}")
    if campaign_names:
        where.append(f"campaign_name IN ({', '.join('?' for _ in campaign_names)})")
        params += campaign_names
        desc.append("campaign in [" + ", ".join(campaign_names) + "]")
    if devices:
        where.append(f"upper(device) IN ({', '.join('upper(?)' for _ in devices)})")
        params += devices
        desc.append("device in [" + ", ".join(devices) + "]")
    return (" AND " + " AND ".join(where)) if where else "", params, "; ".join(desc)


def aggregate_ads(
    db: ClientDB, table: str, period: Period, group_cols: list[str], extra_where: str, extra_params: list[Any],
) -> tuple[dict[tuple, dict[str, Any]], str]:
    """Sum additive Ads metrics per group for one period. Returns ({group: agg}, displayed SQL)."""
    sel = ", ".join(f'"{c}"' for c in group_cols)
    share_cols = ""
    if table == "ads_campaign_daily":
        # Impression share is a ratio: aggregate via eligible impressions (impressions / share).
        share_cols = """,
          sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share END) AS eligible,
          sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share
                   * search_budget_lost_impression_share END) AS budget_lost_eligible,
          sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share
                   * search_rank_lost_impression_share END) AS rank_lost_eligible,
          sum(CASE WHEN search_impression_share > 0 THEN impressions END) AS share_impressions"""
    sql = f"""
        SELECT {sel + ',' if sel else ''}
          sum(impressions) AS impressions, sum(clicks) AS clicks, sum(cost) AS cost,
          sum(conversions) AS conversions, sum(conversions_value) AS conversions_value,
          count(*) AS n_rows, count(DISTINCT date) AS n_days, list(row_id ORDER BY row_id) AS row_ids
          {share_cols}
        FROM {table}
        WHERE date BETWEEN ? AND ? {extra_where}
        {'GROUP BY ' + sel if sel else ''}
        {'ORDER BY ' + sel if sel else ''}"""
    params = [period.start, period.end, *extra_params]
    res = db.query(sql, params)
    out: dict[tuple, dict[str, Any]] = {}
    for row in res.dicts():
        key = tuple(str(row[c]) for c in group_cols) if group_cols else ("TOTAL",)
        if row["n_rows"] == 0:
            continue
        out[key] = row
    return out, display_sql(sql, params)


def derived(agg: dict[str, Any] | None, metric: str) -> Decimal | None:
    if agg is None:
        return None
    g = lambda k: Decimal(agg[k]) if agg.get(k) is not None else None  # noqa: E731
    if metric in ("impressions", "clicks", "cost", "conversions", "conversions_value"):
        return g(metric) if g(metric) is not None else Decimal(0)
    if metric == "cost_per_conversion":
        return div(g("cost"), g("conversions"))
    if metric == "cpc":
        return div(g("cost"), g("clicks"))
    if metric == "conversion_rate":
        v = div(g("conversions"), g("clicks"))
        return None if v is None else v * 100
    if metric == "ctr":
        v = div(g("clicks"), g("impressions"))
        return None if v is None else v * 100
    if metric == "roas":
        return div(g("conversions_value"), g("cost"))
    if metric in ("search_impression_share", "search_budget_lost_impression_share",
                  "search_rank_lost_impression_share"):
        eligible = agg.get("eligible")
        if not eligible:
            return None
        eligible = Decimal(str(eligible))
        num = {
            "search_impression_share": agg.get("share_impressions"),
            "search_budget_lost_impression_share": agg.get("budget_lost_eligible"),
            "search_rank_lost_impression_share": agg.get("rank_lost_eligible"),
        }[metric]
        v = div(Decimal(str(num)), eligible)
        return None if v is None else v * 100
    raise ToolInputError(f"unknown metric {metric!r}; choose from {sorted(METRIC_UNITS)}")


def add_change_cells(t: FactTable, label: str, unit: str, a: Decimal | None, b: Decimal | None) -> list:
    """Cells: A, B, change, % change (percent metrics: change in percentage points, no % change)."""
    fa = t.fact(f"{label} · A", a, unit)
    fb = t.fact(f"{label} · B", b, unit)
    if unit == "percent":
        fc = t.fact(f"{label} · change (pp)", sub(a, b), "pp", signed=True)
        return [fa, fb, fc, "—"]
    fc = t.fact(f"{label} · change", sub(a, b), unit, signed=True)
    fp = t.fact(f"{label} · % change", pct_change(a, b), "percent", signed=True)
    return [fa, fb, fc, fp]


def metrics_comparison(
    ctx: ToolContext, *, tool: str, table: str, groups: dict[str, list[str]], group_by: str,
    params: dict[str, Any], metrics: list[str], prior: Period, last: Period, where: str,
    where_params: list[Any], filter_desc: str, top_n: int | None = None, title: str,
) -> tuple[Evidence, dict[str, Any], dict]:
    if group_by not in groups:
        raise ToolInputError(f"group_by must be one of {sorted(groups)}")
    for m in metrics:
        if m not in METRIC_UNITS:
            raise ToolInputError(f"unknown metric {m!r}; choose from {sorted(METRIC_UNITS)}")
    cols = groups[group_by]
    a, sql_a = aggregate_ads(ctx.db, table, prior, cols, where, where_params)
    b, sql_b = aggregate_ads(ctx.db, table, last, cols, where, where_params)
    tot_a, _ = aggregate_ads(ctx.db, table, prior, [], where, where_params)
    tot_b, _ = aggregate_ads(ctx.db, table, last, [], where, where_params)
    ids = sorted({i for d in (a, b) for r in d.values() for i in r["row_ids"]})
    ev = ctx.ledger.new_evidence(
        tool, params,
        filters=f"{table}; A = {prior.label()}, B = {last.label()}; {filter_desc or 'no other filters'}",
        sql=[sql_a, sql_b],
        calculation="Sums per group and period in SQL; ratios computed in Python Decimal from the sums "
                    "(cost/conversions, cost/clicks, conversions/clicks, clicks/impressions); impression "
                    "share = impressions / eligible impressions.",
        source_ids={f"{table}.row_id": ids}, row_count=len(ids),
    )
    keys = sorted(set(a) | set(b), key=lambda k: -float((b.get(k) or a.get(k) or {}).get("cost") or 0))
    if top_n and group_by in ("keyword", "keyword_device"):
        def movement(k):
            return abs((Decimal((b.get(k) or {}).get("cost") or 0)) - Decimal((a.get(k) or {}).get("cost") or 0))
        keys = sorted(keys, key=movement, reverse=True)[:top_n]
    t = FactTable(ctx.ledger, ev, title, [
        "group", "metric", f"A {prior.short()}", f"B {last.short()}", "change", "% change"])
    rows_out = [("TOTAL (filtered)", tot_a.get(("TOTAL",)), tot_b.get(("TOTAL",)))]
    rows_out += [(" / ".join(k), a.get(k), b.get(k)) for k in keys]
    for name, ra, rb in rows_out:
        for m in metrics:
            va, vb = derived(ra, m), derived(rb, m)
            if va is None and vb is None and m in SEARCH_SHARE_METRICS:
                continue
            unit = METRIC_UNITS[m]
            label = f"{name} · {m}"
            cells = add_change_cells(t, label, unit, va, vb)
            t.add([name, m, *cells])
            ev.strings.append(name)
    out = evidence_header(ev) | {"period_A": prior.label(), "period_B": last.label(), "table": t.finish()}
    for p, agg in ((prior, tot_a), (last, tot_b)):
        r = agg.get(("TOTAL",))
        if r and r["n_days"] < p.days:
            msg = f"Only {r['n_days']} of {p.days} days have data in {p.label()}."
            flag(ev, "MISSING_DAYS", msg)
            out.setdefault("flags", []).append(msg)
    return ev, out, {"a": a, "b": b, "tot_a": tot_a, "tot_b": tot_b}


def ads_campaign_metrics(
    ctx: ToolContext, client_id: str, start_date: str | None = None, end_date: str | None = None,
    compare_start_date: str | None = None, compare_end_date: str | None = None, group_by: str = "campaign",
    campaign_type: str | None = None, campaign_names: list[str] | None = None,
    devices: list[str] | None = None, metrics: list[str] | None = None,
) -> dict[str, Any]:
    params = {k: v for k, v in locals().items() if k != "ctx" and v is not None}
    try:
        ctx.check(client_id, "ads_campaign_metrics")
    except PermissionDenied as exc:
        return ctx.refusal(exc, params)
    prior, last = ctx.periods(start_date, end_date, compare_start_date, compare_end_date)
    where, wp, desc = _filters_sql(campaign_type, campaign_names, devices)
    m = list(metrics or DEFAULT_METRICS)
    if metrics is None and (campaign_type or "").upper() == "SEARCH":
        m += SEARCH_SHARE_METRICS
    _, out, _ = metrics_comparison(
        ctx, tool="ads_campaign_metrics", table="ads_campaign_daily", groups=GROUPS_CAMPAIGN,
        group_by=group_by, params=params, metrics=m, prior=prior, last=last, where=where, where_params=wp,
        filter_desc=desc, title=f"Google Ads campaign metrics by {group_by}",
    )
    return out


def ads_keyword_metrics(
    ctx: ToolContext, client_id: str, start_date: str | None = None, end_date: str | None = None,
    compare_start_date: str | None = None, compare_end_date: str | None = None, group_by: str = "keyword",
    campaign_names: list[str] | None = None, devices: list[str] | None = None,
    metrics: list[str] | None = None, top_n: int = 12,
) -> dict[str, Any]:
    params = {k: v for k, v in locals().items() if k != "ctx" and v is not None}
    try:
        ctx.check(client_id, "ads_keyword_metrics")
    except PermissionDenied as exc:
        return ctx.refusal(exc, params)
    prior, last = ctx.periods(start_date, end_date, compare_start_date, compare_end_date)
    where, wp, desc = _filters_sql(None, campaign_names, devices)
    m = [x for x in (metrics or DEFAULT_METRICS) if x not in SEARCH_SHARE_METRICS]
    _, out, _ = metrics_comparison(
        ctx, tool="ads_keyword_metrics", table="ads_keyword_daily", groups=GROUPS_KEYWORD,
        group_by=group_by, params=params, metrics=m, prior=prior, last=last, where=where, where_params=wp,
        filter_desc=desc + ("; " if desc else "") + f"top {top_n} groups by absolute cost change",
        top_n=max(1, min(int(top_n), 40)), title=f"Google Ads keyword metrics by {group_by} (Search only)",
    )
    return out


# ---- change history -----------------------------------------------------------------------------
def categorize(resource_type: str, change_type: str) -> str:
    rt, ct = (resource_type or "").upper(), (change_type or "").upper()
    if rt == "CONVERSION_ACTION" or "CONVERSION" in ct or "ATTRIBUTION" in ct or "COUNTING" in ct:
        return "tracking"
    if "BUDGET" in rt or "BUDGET" in ct:
        return "budget"
    if "BID" in ct or "BIDDING" in ct or "TARGET_CPA" in ct or "TARGET_ROAS" in ct:
        return "bidding"
    if "URL" in ct:
        return "landing_page"
    if "KEYWORD" in rt or "KEYWORD" in ct:
        return "keyword"
    if rt.startswith("AD") and ("AD_COPY" in ct or "AD" == rt or "ASSET" in ct):
        return "ad"
    if "STATUS" in ct or "PAUSED" in ct or "ENABLED" in ct:
        return "status"
    return "uncategorised"


GENERIC_NAME_WORDS = {"search", "sem", "ppc", "campaign", "google", "ads", "display", "pmax", "shopping", "video",
                      "exact", "broad", "phrase", "the", "and", "all", "rsa", "final", "url", "ad", "group"}


def map_resource_to_campaign(resource_type: str, resource_name: str, campaigns: list[str]) -> tuple[str | None, str]:
    """Which campaign a change applies to: exact name match, inferred from the name, or account-wide."""
    if (resource_type or "").upper() == "CONVERSION_ACTION":
        return None, "account-wide (conversion tracking)"
    if resource_name in campaigns:
        return resource_name, "exact"
    # Otherwise match a distinctive word of exactly one campaign name ("Brand RSA #3" -> "Search - Brand",
    # "SEM | Brand | Exact" -> Brand), ignoring words every account uses.
    def words(name: str) -> set[str]:
        return {w.lower() for w in re.split(r"[^A-Za-z0-9]+", name or "") if len(w) >= 3} - GENERIC_NAME_WORDS
    hits = [c for c in campaigns if words(c) & words(resource_name) and
            not any(words(c) & words(resource_name) <= words(o) for o in campaigns if o != c)]
    if len(hits) == 1:
        return hits[0], "inferred from resource name"
    return None, "unmapped"


def load_change_events(ctx: ToolContext) -> list[dict[str, Any]]:
    res = ctx.db.query(
        "SELECT change_event_id, timestamp_utc, resource_type, resource_name, change_type, old_value, new_value "
        "FROM ads_change_history ORDER BY timestamp_utc, change_event_id"
    ).dicts()
    try:
        tz = ZoneInfo(str(ctx.meta.get("timezone") or "UTC"))
    except (ZoneInfoNotFoundError, ValueError):
        tz = ZoneInfo("UTC")
    campaigns = [c["campaign_name"] for c in ctx.db.campaigns]
    events, last_value = [], {}
    for r in res:
        ts: datetime = r["timestamp_utc"].replace(tzinfo=timezone.utc)
        local = ts.astimezone(tz)
        camp, how = map_resource_to_campaign(r["resource_type"], r["resource_name"], campaigns)
        # Only edits of a setting form a chain (old value = previous new value). Additions and removals
        # (e.g. KEYWORD_ADDED) are independent events, so they are never "inconsistent".
        key = (r["resource_name"], r["change_type"])
        additive = re.search(r"(ADDED|REMOVED|CREATED|DELETED)$", (r["change_type"] or "").upper()) or not r["old_value"]
        inconsistent = not additive and key in last_value and (r["old_value"] or "") != (last_value[key] or "")
        if not additive:
            last_value[key] = r["new_value"]
        events.append({
            "change_event_id": r["change_event_id"],
            "timestamp_utc": ts.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "local_time": local.strftime("%Y-%m-%d %H:%M %Z"),
            "weekday_local": local.strftime("%A"),
            "date_local": local.date(),
            "resource_type": r["resource_type"],
            "resource_name": r["resource_name"],
            "change_type": r["change_type"],
            "old_value": r["old_value"],
            "new_value": r["new_value"],
            "category": categorize(r["resource_type"], r["change_type"]),
            "campaign": camp,
            "campaign_match": how,
            "inconsistent_with_previous": bool(inconsistent),
        })
    return events


def register_change_event(ctx: ToolContext, ev: Evidence, e: dict[str, Any]) -> dict[str, str]:
    """Record a change event's text in the evidence, and give each numeric old/new value (a budget, a bid,
    a target) a fact handle so the model cites it instead of typing the number."""
    ev.strings += [e["change_event_id"], e["resource_name"] or "", e["local_time"], e["timestamp_utc"]]
    figures = {}
    unit = "currency" if e["category"] in ("budget", "bidding") else "decimal"
    for side in ("old_value", "new_value"):
        value = e[side] or ""
        if re.search(r"[A-Za-z]", value):
            ev.strings.append(value)  # a phrase such as "TARGET_CPA (target 30.00)" may be quoted whole
        nums = re.findall(r"(?<![\w.])\d+(?:\.\d+)?(?![\w.])", value)
        if len(nums) == 1:
            f = ctx.ledger.fact(ev, f"{e['change_event_id']} · {e['change_type']} · {side.replace('_', ' ')}",
                                Decimal(nums[0]), unit)
            figures[f"{side}_figure"] = f.model_view()
    return figures


def ads_change_history(
    ctx: ToolContext, client_id: str, start_date: str | None = None, end_date: str | None = None,
    category: str | None = None, resource_name_contains: str | None = None,
) -> dict[str, Any]:
    params = {k: v for k, v in locals().items() if k != "ctx" and v is not None}
    try:
        ctx.check(client_id, "ads_change_history")
    except PermissionDenied as exc:
        return ctx.refusal(exc, params)
    prior, last = ctx.periods(None, None)
    start = ctx._parse(start_date) if start_date else ctx.data_start
    end = ctx._parse(end_date) if end_date else ctx.data_end
    events = load_change_events(ctx)

    def keep(e: dict[str, Any]) -> bool:
        if not (start <= e["date_local"] <= end):
            return False
        if category and e["category"] != category:
            return False
        if resource_name_contains and resource_name_contains.lower() not in (e["resource_name"] or "").lower():
            return False
        return True

    selected = [e for e in events if keep(e)]
    desc = [f"local date {start} to {end} ({ctx.meta.get('timezone')})"]
    if category:
        desc.append(f"category = {category}")
    if resource_name_contains:
        desc.append(f"resource_name contains '{resource_name_contains}'")
    sql = ("SELECT change_event_id, timestamp_utc, resource_type, resource_name, change_type, old_value, "
           "new_value FROM ads_change_history ORDER BY timestamp_utc, change_event_id")
    ev = ctx.ledger.new_evidence(
        "ads_change_history", params, filters="ads_change_history; " + "; ".join(desc), sql=[sql],
        calculation="Category, campaign mapping, local time and weekday derived in Python from each event; "
                    "user emails are withheld.",
        source_ids={"ads_change_history.change_event_id": [e["change_event_id"] for e in selected]},
        row_count=len(selected),
    )

    def view(e: dict[str, Any]) -> dict[str, Any]:
        in_period = ("last week (B)" if last.start <= e["date_local"] <= last.end
                     else "week before (A)" if prior.start <= e["date_local"] <= prior.end else "outside A/B")
        figures = register_change_event(ctx, ev, e)
        return {k: v for k, v in e.items() if k != "date_local"} | figures | {"default_period": in_period}

    out = evidence_header(ev) | {
        "timezone": ctx.meta.get("timezone"),
        "default_periods": {"A": prior.label(), "B": last.label()},
        "events": [view(e) for e in selected],
    }
    if not selected:
        # Say what *is* there so a false premise ("the change on Tuesday") can be answered.
        nearest = sorted(events, key=lambda e: abs((e["date_local"] - end).days))[:5]
        out["note"] = "No events match the filters. Nearest events in the account (any category):"
        out["nearest_events"] = [view(e) for e in nearest]
        ev.source_ids["ads_change_history.change_event_id"] = [e["change_event_id"] for e in nearest]
    bad = [e["change_event_id"] for e in selected if e["inconsistent_with_previous"]]
    if bad:
        msg = (f"Change history is internally inconsistent for {', '.join(bad)}: the old value does not match "
               "the previous change's new value (possible missing or duplicate events).")
        flag(ev, "CHANGE_HISTORY_INCONSISTENT", msg, "info")
        out["flags"] = [msg]
    return out
