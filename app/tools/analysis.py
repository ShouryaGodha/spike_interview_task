"""Analysis tools: decomposition, trend/noise floor, change-event impact, Ads vs GA4 cross-check,
and the one-call investigation playbook."""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import Any

from app.guard import PermissionDenied
from app.tools.ads import (
    GROUPS_CAMPAIGN,
    METRIC_UNITS,
    SEARCH_SHARE_METRICS,
    _filters_sql,
    add_change_cells,
    aggregate_ads,
    derived,
    load_change_events,
    metrics_comparison,
    register_change_event,
)
from app.tools.calc import Period, complete_weeks, decompose_ratio, div, pct_change, rounded_parts, sub
from app.tools.context import FactTable, ToolContext, ToolInputError, evidence_header, flag
from app.tools.ga4 import NON_PAID_CHANNELS, TRAFFIC_CLASS_RULE, aggregate_ga4, ga4_comparison, ga4_filters

ZERO = Decimal(0)

# metric -> (numerator column, denominator column, scale, unit of the metric, factor split?)
RATIO_METRICS = {
    "cost_per_conversion": ("cost", "conversions", 1, "currency", True),
    "cpc": ("cost", "clicks", 1, "currency", False),
    "conversion_rate": ("conversions", "clicks", 100, "percent", False),
    "ctr": ("clicks", "impressions", 100, "percent", False),
    "roas": ("conversions_value", "cost", 1, "ratio", False),
    "ga4_conversion_rate": ("key_event_conversions", "sessions", 100, "percent", False),
}
ADDITIVE_METRICS = {
    "cost": "currency", "conversions": "decimal", "clicks": "count", "impressions": "count",
    "conversions_value": "currency", "sessions": "count", "key_event_conversions": "decimal",
    "purchase_revenue": "currency",
}
GA4_ONLY = {"ga4_conversion_rate", "sessions", "key_event_conversions", "purchase_revenue"}
ADS_SEGMENTS = {"campaign": ("ads_campaign_daily", ["campaign_name"]),
                "device": ("ads_campaign_daily", ["device"]),
                "campaign_device": ("ads_campaign_daily", ["campaign_name", "device"]),
                "campaign_type": ("ads_campaign_daily", ["campaign_type"]),
                "keyword": ("ads_keyword_daily", ["campaign_name", "keyword", "match_type"])}
GA4_SEGMENTS = {"source_medium": ("ga4_source_medium", ["source_medium"]),
                "traffic_class": ("ga4_source_medium", ["traffic_class"]),
                "channel": ("ga4_source_medium", ["channel"]),
                "landing_page": ("ga4_landing_page", ["landing_page"])}
# Order in which change events are impact-tested (every category is tested; this only sets priority).
TRIGGER_CATEGORIES = ("tracking", "bidding", "budget", "landing_page", "keyword", "status", "ad", "uncategorised")
MAX_IMPACT_TESTS = 8


def _contrib_unit(metric_unit: str) -> str:
    return "pp" if metric_unit == "percent" else metric_unit


# ---- decomposition --------------------------------------------------------------------------------
def decompose_metric_change(
    ctx: ToolContext, client_id: str, metric: str = "cost_per_conversion", segment_by: str = "campaign",
    campaign_type: str | None = "SEARCH", campaign_names: list[str] | None = None,
    traffic_classes: list[str] | None = None, start_date: str | None = None, end_date: str | None = None,
    compare_start_date: str | None = None, compare_end_date: str | None = None, max_segments: int = 15,
) -> dict[str, Any]:
    params = {k: v for k, v in locals().items() if k != "ctx" and v is not None}
    try:
        ctx.check(client_id, "decompose_metric_change")
    except PermissionDenied as exc:
        return ctx.refusal(exc, params)
    prior, last = ctx.periods(start_date, end_date, compare_start_date, compare_end_date)
    ev, out = _decompose(ctx, params, metric, segment_by, campaign_type, campaign_names, traffic_classes,
                         prior, last, max_segments)
    return out


def _decompose(ctx, params, metric, segment_by, campaign_type, campaign_names, traffic_classes, prior, last,
               max_segments=15):
    is_ga4 = metric in GA4_ONLY
    segs = GA4_SEGMENTS if is_ga4 else ADS_SEGMENTS
    if segment_by not in segs:
        raise ToolInputError(f"segment_by for {metric} must be one of {sorted(segs)}")
    if metric not in RATIO_METRICS and metric not in ADDITIVE_METRICS:
        raise ToolInputError(f"metric must be one of {sorted(RATIO_METRICS) + sorted(ADDITIVE_METRICS)}")
    table, cols = segs[segment_by]
    if is_ga4:
        where, wp, desc = ga4_filters(traffic_classes, None, None)
        a, sql_a = aggregate_ga4(ctx.db, table, prior, cols, where, wp)
        b, sql_b = aggregate_ga4(ctx.db, table, last, cols, where, wp)
        desc = (desc or "all GA4 traffic") + f"; traffic classes: {TRAFFIC_CLASS_RULE}"
    else:
        ctype = None if table == "ads_keyword_daily" else campaign_type
        where, wp, desc = _filters_sql(ctype, campaign_names, None)
        a, sql_a = aggregate_ads(ctx.db, table, prior, cols, where, wp)
        b, sql_b = aggregate_ads(ctx.db, table, last, cols, where, wp)
        if table == "ads_keyword_daily":
            desc = (desc + "; " if desc else "") + "keyword table (Search campaigns only)"
    ids = sorted({i for d in (a, b) for r in d.values() for i in r["row_ids"]})
    ratio = metric in RATIO_METRICS
    if ratio:
        num_col, den_col, scale, unit, factors = RATIO_METRICS[metric]
        formula = (f"{metric} = {'100 x ' if scale != 1 else ''}sum({num_col}) / sum({den_col}). Contribution of "
                   f"segment s = d{num_col}_s x (1/{den_col}_A + 1/{den_col}_B)/2 - d{den_col}_s x "
                   f"({num_col}_A + {num_col}_B) / (2 x {den_col}_A x {den_col}_B), times {scale}. This is an "
                   "exact identity: contributions sum to the total change; only display rounding remains.")
        if factors:
            formula += (" Factor split per segment (midpoint weights, also exact): cost = clicks x CPC and "
                        "conversions = clicks x conversion rate, giving click-volume, CPC and conversion-rate "
                        "effects.")
    else:
        unit = ADDITIVE_METRICS[metric]
        num_col, den_col, scale, factors = metric, None, 1, False
        formula = f"{metric} is additive: contribution of segment s = {metric}_B,s - {metric}_A,s."
    ev = ctx.ledger.new_evidence(
        "decompose_metric_change", params,
        filters=f"{table}; A = {prior.label()}, B = {last.label()}; segment_by = {segment_by}; "
                f"{desc or 'no other filters'}",
        sql=[sql_a, sql_b], calculation=formula,
        source_ids={f"{table}.row_id": ids}, row_count=len(ids),
    )
    keys = sorted(set(a) | set(b))
    name = lambda k: " / ".join(k)  # noqa: E731
    for k in keys:
        ev.strings.append(name(k))
    g = lambda d, k, col: Decimal((d.get(k) or {}).get(col) or 0)  # noqa: E731

    out: dict[str, Any] = evidence_header(ev) | {"metric": metric, "segment_by": segment_by,
                                                 "period_A": prior.label(), "period_B": last.label(),
                                                 "method": formula}
    t = FactTable(ctx.ledger, ev, f"Contribution to the change in {metric} by {segment_by}",
                  ["segment", f"{num_col} A", f"{num_col} B"] + ([f"{den_col} A", f"{den_col} B"] if ratio else [])
                  + ["contribution", "share of change"])
    cu = _contrib_unit(unit)
    if ratio:
        seg_in = {}
        for k in keys:
            seg_in[name(k)] = {"num_a": g(a, k, num_col), "num_b": g(b, k, num_col), "den_a": g(a, k, den_col),
                               "den_b": g(b, k, den_col), "clicks_a": g(a, k, "clicks"), "clicks_b": g(b, k, "clicks")}
        dec = decompose_ratio(seg_in, with_factors=factors)
        if dec.change is None:
            out["error"] = f"{metric} is undefined ({dec.undefined_reason}); no decomposition possible."
            ev.notes.append(out["error"])
            return ev, out
        total = dec.change * scale
        va, vb = dec.value_a * scale, dec.value_b * scale
        ev.data = {"kind": "ratio", "metric": metric, "scale": scale, "unit": _contrib_unit(unit), "factors": factors,
                   "total": total, "value_a": va, "value_b": vb, "segments": {
                       s.segment: {**{k: seg_in[s.segment][k] for k in seg_in[s.segment]}, "all": s.total * scale,
                                   **({"click_volume": s.volume_part * scale, "cpc": s.price_part * scale,
                                       "conversion_rate": s.rate_part * scale} if s.volume_part is not None else {})}
                       for s in dec.segments}}
        f_a = ctx.ledger.fact(ev, f"{metric} · total · A {prior.short()}", va, unit)
        f_b = ctx.ledger.fact(ev, f"{metric} · total · B {last.short()}", vb, unit)
        f_d = ctx.ledger.fact(ev, f"{metric} · total change A→B", total, cu, signed=True,
                              dp=2 if cu == "pp" else None)
        f_p = ctx.ledger.fact(ev, f"{metric} · total % change A→B", pct_change(va, vb), "percent", signed=True)
        segs_sorted = sorted(dec.segments, key=lambda s: -abs(s.total))
        shown, rest = segs_sorted[:max_segments], segs_sorted[max_segments:]
        parts = [s.total * scale for s in shown] + ([sum((s.total for s in rest), ZERO) * scale] if rest else [])
        rparts, _, remainder = rounded_parts(parts, total, 2)
        for s, rp in zip(shown, rparts):
            cf = t.fact(f"{s.segment} · contribution to {metric} change", s.total * scale, cu, signed=True, dp=2)
            sh = t.fact(f"{s.segment} · share of {metric} change", div(s.total * scale * 100, total), "percent")
            t.add([s.segment,
                   t.fact(f"{s.segment} · {num_col} A", s.num_a, METRIC_UNITS.get(num_col, ADDITIVE_METRICS.get(num_col, "decimal"))),
                   t.fact(f"{s.segment} · {num_col} B", s.num_b, METRIC_UNITS.get(num_col, ADDITIVE_METRICS.get(num_col, "decimal"))),
                   t.fact(f"{s.segment} · {den_col} A", s.den_a, METRIC_UNITS.get(den_col, ADDITIVE_METRICS.get(den_col, "decimal"))),
                   t.fact(f"{s.segment} · {den_col} B", s.den_b, METRIC_UNITS.get(den_col, ADDITIVE_METRICS.get(den_col, "decimal"))),
                   cf, sh])
        if rest:
            t.add([f"{len(rest)} other segments", "", "", "", "",
                   t.fact(f"{len(rest)} other segments · contribution", parts[-1], cu, signed=True, dp=2), ""])
        t.add(["Rounding remainder (display only)", "", "", "", "",
               t.fact(f"{metric} · rounding remainder", remainder, cu, signed=True, dp=2), ""])
        t.add(["TOTAL CHANGE", "", "", "", "", t.fact(f"{metric} · total change (2 dp)", total, cu, signed=True, dp=2),
               "100.0%"])
        out["summary"] = {"A": f_a.model_view(), "B": f_b.model_view(), "change": f_d.model_view(),
                          "pct_change": f_p.model_view()}
        out["table"] = t.finish()
        if factors:
            ft = FactTable(ctx.ledger, ev, f"Factor split of each segment's contribution to {metric}",
                           ["segment", "click volume effect", "CPC effect", "conversion-rate effect", "total"])
            for s in shown:
                if s.volume_part is None:
                    ft.add([s.segment, "n/a (zero clicks in a period)", "", "",
                            ft.fact(f"{s.segment} · factor total", s.total * scale, cu, signed=True, dp=2)])
                    continue
                ft.add([s.segment,
                        ft.fact(f"{s.segment} · click-volume effect on {metric}", s.volume_part * scale, cu, signed=True, dp=2),
                        ft.fact(f"{s.segment} · CPC effect on {metric}", s.price_part * scale, cu, signed=True, dp=2),
                        ft.fact(f"{s.segment} · conversion-rate effect on {metric}", s.rate_part * scale, cu, signed=True, dp=2),
                        ft.fact(f"{s.segment} · factor total", s.total * scale, cu, signed=True, dp=2)])
            out["factor_table"] = ft.finish()
        out["note"] = ("Contributions are arithmetic drivers, not causes. Map them to change events with "
                       "change_event_impact before labelling causes.")
    else:
        ta = sum((g(a, k, num_col) for k in keys), ZERO)
        tb = sum((g(b, k, num_col) for k in keys), ZERO)
        total = tb - ta
        ev.data = {"kind": "additive", "metric": metric, "unit": unit, "factors": False, "total": total,
                   "segments": {name(k): {"a": g(a, k, num_col), "b": g(b, k, num_col),
                                          "all": g(b, k, num_col) - g(a, k, num_col)} for k in keys}}
        f_a = ctx.ledger.fact(ev, f"{metric} · total · A {prior.short()}", ta, unit)
        f_b = ctx.ledger.fact(ev, f"{metric} · total · B {last.short()}", tb, unit)
        f_d = ctx.ledger.fact(ev, f"{metric} · total change A→B", total, unit, signed=True)
        f_p = ctx.ledger.fact(ev, f"{metric} · total % change A→B", pct_change(ta, tb), "percent", signed=True)
        rows = sorted(keys, key=lambda k: -abs(g(b, k, num_col) - g(a, k, num_col)))[:max_segments]
        for k in rows:
            d = g(b, k, num_col) - g(a, k, num_col)
            t.add([name(k), t.fact(f"{name(k)} · {metric} A", g(a, k, num_col), unit),
                   t.fact(f"{name(k)} · {metric} B", g(b, k, num_col), unit),
                   t.fact(f"{name(k)} · contribution to {metric} change", d, unit, signed=True),
                   t.fact(f"{name(k)} · share of {metric} change", div(d * 100, total), "percent")])
        if len(keys) > len(rows):
            other = total - sum((g(b, k, num_col) - g(a, k, num_col) for k in rows), ZERO)
            t.add([f"{len(keys) - len(rows)} other segments", "", "",
                   t.fact(f"other segments · contribution to {metric} change", other, unit, signed=True), ""])
        t.add(["TOTAL CHANGE", f_a, f_b, f_d, "100.0%"])
        out["summary"] = {"A": f_a.model_view(), "B": f_b.model_view(), "change": f_d.model_view(),
                          "pct_change": f_p.model_view()}
        out["table"] = t.finish()
    return ev, out


# ---- trend / noise floor -------------------------------------------------------------------------
def weekly_trend(
    ctx: ToolContext, client_id: str, metric: str = "cost_per_conversion", campaign_type: str | None = "SEARCH",
    campaign_names: list[str] | None = None,
) -> dict[str, Any]:
    params = {k: v for k, v in locals().items() if k != "ctx" and v is not None}
    try:
        ctx.check(client_id, "weekly_trend")
    except PermissionDenied as exc:
        return ctx.refusal(exc, params)
    return _weekly_trend(ctx, params, metric, campaign_type, campaign_names)[1]


def _weekly_trend(ctx, params, metric, campaign_type, campaign_names):
    if metric not in METRIC_UNITS:
        raise ToolInputError(f"metric must be one of {sorted(METRIC_UNITS)}")
    weeks = complete_weeks(ctx.data_start, ctx.data_end)
    where, wp, desc = _filters_sql(campaign_type, campaign_names, None)
    unit = METRIC_UNITS[metric]
    values, sqls, ids = [], [], set()
    for w in weeks:
        agg, sql = aggregate_ads(ctx.db, "ads_campaign_daily", w, [], where, wp)
        r = agg.get(("TOTAL",))
        values.append(derived(r, metric) if r else None)
        ids.update(r["row_ids"] if r else [])
        sqls.append(sql)
    ev = ctx.ledger.new_evidence(
        "weekly_trend", params,
        filters=f"ads_campaign_daily; complete Mon-Sun weeks {weeks[0].start} to {weeks[-1].end}; "
                f"{desc or 'all campaigns'}",
        sql=sqls[:1] + ([f"-- same query repeated for each of {len(weeks)} weeks"] if len(sqls) > 1 else []),
        calculation=f"{metric} per complete week from weekly sums; week-over-week % changes; range of the "
                    "weeks before the latest week.",
        source_ids={"ads_campaign_daily.row_id": sorted(ids)}, row_count=len(ids),
        periods=f"complete weeks {weeks[0].start} to {weeks[-1].end}",
    )
    t = FactTable(ctx.ledger, ev, f"Weekly {metric} ({desc or 'all campaigns'})",
                  ["week", metric, "week-over-week % change"])
    prev = None
    wow = []
    for w, v in zip(weeks, values):
        ch = pct_change(prev, v)
        wow.append(ch)
        t.add([w.short(), t.fact(f"{metric} · week {w.short()}", v, unit),
               t.fact(f"{metric} · WoW % change · week {w.short()}", ch, "percent", signed=True) if ch is not None else "—"])
        ev.strings.append(w.short())
        prev = v
    out = evidence_header(ev) | {"metric": metric, "table": t.finish()}
    hist = [v for v in values[:-1] if v is not None]
    if len(hist) >= 2 and values[-1] is not None:
        lo, hi = min(hist), max(hist)
        mean = sum(hist, ZERO) / len(hist)
        last_v, base_v = values[-1], values[-2]
        hist_wow = [abs(c) for c in wow[1:-1] if c is not None]
        f_lo = ctx.ledger.fact(ev, f"{metric} · lowest week before latest", lo, unit)
        f_hi = ctx.ledger.fact(ev, f"{metric} · highest week before latest", hi, unit)
        f_mean = ctx.ledger.fact(ev, f"{metric} · mean of weeks before latest", mean, unit)
        f_vs_mean = ctx.ledger.fact(ev, f"{metric} · latest week vs mean of earlier weeks (% change)",
                                    pct_change(mean, last_v), "percent", signed=True)
        f_maxwow = ctx.ledger.fact(ev, f"{metric} · largest absolute WoW % change before latest week",
                                   max(hist_wow) if hist_wow else None, "percent")
        out["noise_floor"] = {"weeks_before_latest": len(hist), "lowest": f_lo.model_view(),
                              "highest": f_hi.model_view(), "mean": f_mean.model_view(),
                              "latest_vs_mean": f_vs_mean.model_view(),
                              "largest_prior_wow_move": f_maxwow.model_view()}
        if lo <= last_v <= hi:
            msg = (f"The latest week's {metric} is within the range of the previous {len(hist)} weeks; "
                   "the change may be normal variation.")
            flag(ev, "WITHIN_NORMAL_RANGE", msg)
            out["flags"] = [msg]
        if base_v is not None and (base_v == min(hist) or base_v == max(hist)):
            which = "lowest" if base_v == min(hist) else "highest"
            msg = (f"The comparison week (week before last) had the {which} {metric} of the previous "
                   f"{len(hist)} weeks, which exaggerates a week-over-week change; also compare with the mean.")
            flag(ev, "COMPARISON_WEEK_EXTREME", msg, "info")
            out.setdefault("flags", []).append(msg)
    return ev, out


# ---- change-event impact -------------------------------------------------------------------------
IMPACT_METRICS = ["cost", "conversions", "clicks", "cost_per_conversion", "cpc", "conversion_rate"]


def change_event_impact(
    ctx: ToolContext, client_id: str, change_event_id: str, window_days: int = 7,
) -> dict[str, Any]:
    params = {k: v for k, v in locals().items() if k != "ctx" and v is not None}
    try:
        ctx.check(client_id, "change_event_impact")
    except PermissionDenied as exc:
        return ctx.refusal(exc, params)
    return _impact(ctx, params, change_event_id, window_days)[1]


def _per_day(agg: dict[str, Any] | None, days: int, metric: str) -> Decimal | None:
    v = derived(agg, metric) if agg else None
    if v is not None and metric in ("cost", "conversions", "clicks", "impressions"):
        return v / days
    return v


def _impact(ctx, params, change_event_id, window_days=7):
    events = load_change_events(ctx)
    match = [e for e in events if e["change_event_id"] == change_event_id]
    if not match:
        raise ToolInputError(f"change_event_id {change_event_id!r} is not in this client's change history")
    e = match[0]
    window_days = max(2, min(int(window_days), 14))
    d: date = e["date_local"]
    pre = Period(max(ctx.data_start, d - timedelta(days=window_days)), d - timedelta(days=1))
    post = Period(d + timedelta(days=1), min(ctx.data_end, d + timedelta(days=window_days)))
    if pre.start > pre.end or post.start > post.end:
        raise ToolInputError("not enough data before or after this event to compare")
    camp_types = {c["campaign_name"]: c["campaign_type"] for c in ctx.db.campaigns}
    target = e["campaign"]
    groups: list[tuple[str, str, list[Any]]] = []
    if target:
        groups.append((f"{target} (changed campaign)", " AND campaign_name = ?", [target]))
        ctype = camp_types.get(target)
        others = [c for c, t in camp_types.items() if t == ctype and c != target]
        if others:
            groups.append((f"other {ctype} campaigns (control)",
                           f" AND campaign_name IN ({', '.join('?' for _ in others)})", others))
    else:
        groups.append(("all campaigns (account-wide change)", "", []))
    sqls, ids = [], set()
    rows = []
    for gname, where, wp in groups:
        pa, sa = aggregate_ads(ctx.db, "ads_campaign_daily", pre, [], where, wp)
        pb, sb = aggregate_ads(ctx.db, "ads_campaign_daily", post, [], where, wp)
        sqls += [sa, sb]
        for agg in (pa, pb):
            r = agg.get(("TOTAL",))
            ids.update(r["row_ids"] if r else [])
        rows.append((gname, pa.get(("TOTAL",)), pb.get(("TOTAL",))))
    ev = ctx.ledger.new_evidence(
        "change_event_impact", params,
        filters=(f"ads_campaign_daily; event {e['change_event_id']} on {d} ({e['local_time']}); "
                 f"before = {pre.label()} ({pre.days} days), after = {post.label()} ({post.days} days); "
                 "event day excluded as partial; volumes are per-day averages"),
        sql=sqls,
        calculation="Daily averages for volumes (sum / days); ratios from period sums; % change after vs before; "
                    "difference between the changed campaign's % change and the control's % change.",
        source_ids={"ads_campaign_daily.row_id": sorted(ids),
                    "ads_change_history.change_event_id": [e["change_event_id"]]},
        row_count=len(ids),
    )
    event_figures = register_change_event(ctx, ev, e)
    ev.periods = f"before {pre.label()} vs after {post.label()} (around {e['change_event_id']})"
    t = FactTable(ctx.ledger, ev, f"Before vs after {e['change_event_id']} ({e['change_type']}: "
                  f"{e['old_value']} → {e['new_value']})",
                  ["group", "metric", f"before {pre.short()}", f"after {post.short()}", "change", "% change"])
    pct: dict[tuple[str, str], Decimal | None] = {}
    metrics = IMPACT_METRICS + (["search_budget_lost_impression_share", "search_impression_share"]
                                if target and camp_types.get(target, "").upper() == "SEARCH" else [])
    for gname, ra, rb in rows:
        ev.strings.append(gname)
        for m in metrics:
            va, vb = _per_day(ra, pre.days, m), _per_day(rb, post.days, m)
            if va is None and vb is None:
                continue
            label = f"{gname} · {m}{' per day' if m in ('cost', 'conversions', 'clicks') else ''}"
            cells = add_change_cells(t, label, METRIC_UNITS[m], va, vb)
            t.add([gname, m + (" / day" if m in ("cost", "conversions", "clicks") else ""), *cells])
            pct[(gname, m)] = pct_change(va, vb) if METRIC_UNITS[m] != "percent" else sub(va, vb)
    out = evidence_header(ev) | {
        "event": {k: v for k, v in e.items() if k != "date_local"} | event_figures,
        "before": pre.label(), "after": post.label(), "table": t.finish(),
    }
    if len(rows) == 2:
        dd = FactTable(ctx.ledger, ev, "Changed campaign minus control (difference in % change, or pp for rates)",
                       ["metric", "difference"])
        for m in metrics:
            a_, b_ = pct.get((rows[0][0], m)), pct.get((rows[1][0], m))
            if a_ is None or b_ is None:
                continue
            unit = "pp"
            dd.add([m, dd.fact(f"{e['change_event_id']} · {m} · changed campaign minus control", a_ - b_, unit,
                               signed=True)])
        out["difference_vs_control"] = dd.finish()
    overlapping = [o for o in events if o["change_event_id"] != e["change_event_id"]
                   and pre.start <= o["date_local"] <= post.end
                   and (o["campaign"] in (None, target) or not target)]
    if overlapping:
        ids_ = [o["change_event_id"] for o in overlapping]
        ev.source_ids["ads_change_history.change_event_id"] += ids_
        ev.strings += ids_
        msg = (f"Other changes in the same window may confound {e['change_event_id']}: "
               + "; ".join(f"{o['change_event_id']} ({o['category']}, {o['resource_name']}, {o['local_time']})"
                           for o in overlapping))
        flag(ev, "OVERLAPPING_CHANGES", msg, subject=e["change_event_id"],
             overlaps=[[o["change_event_id"], o["category"]] for o in overlapping])
        out["overlapping_changes"] = msg
    if not target:
        out["note"] = (f"{e['change_event_id']} is not tied to one campaign ({e['campaign_match']}); there is "
                       "no unaffected control group, so before/after differences cannot be attributed to it alone.")
        ev.notes.append(out["note"])
    return ev, out


# ---- Ads vs GA4 ------------------------------------------------------------------------------------
def ads_ga4_crosscheck(
    ctx: ToolContext, client_id: str, start_date: str | None = None, end_date: str | None = None,
    compare_start_date: str | None = None, compare_end_date: str | None = None,
) -> dict[str, Any]:
    params = {k: v for k, v in locals().items() if k != "ctx" and v is not None}
    try:
        ctx.check(client_id, "ads_ga4_crosscheck")
    except PermissionDenied as exc:
        return ctx.refusal(exc, params)
    prior, last = ctx.periods(start_date, end_date, compare_start_date, compare_end_date)
    return _crosscheck(ctx, params, prior, last)[1]


def _crosscheck(ctx, params, prior, last):
    sqls, ids_ads, ids_ga4 = [], set(), set()

    def ads(period, ctype=None):
        where, wp, _ = _filters_sql(ctype, None, None)
        agg, sql = aggregate_ads(ctx.db, "ads_campaign_daily", period, [], where, wp)
        sqls.append(sql)
        r = agg.get(("TOTAL",))
        ids_ads.update(r["row_ids"] if r else [])
        return r

    def ga4(period, cls, column="traffic_class"):
        agg, sql = aggregate_ga4(ctx.db, "ga4_source_medium", period, [], f" AND {column} = ?", [cls])
        sqls.append(sql)
        r = agg.get(("TOTAL",))
        ids_ga4.update(r["row_ids"] if r else [])
        return r

    data = {
        ("Google Ads · all campaigns", "conversions"): (ads(prior), ads(last)),
        ("Google Ads · SEARCH campaigns", "conversions"): (ads(prior, "SEARCH"), ads(last, "SEARCH")),
        ("GA4 · google_ads_paid (google / cpc)", "key_event_conversions"): (ga4(prior, "google_ads_paid"),
                                                                            ga4(last, "google_ads_paid")),
        ("GA4 · other_paid", "key_event_conversions"): (ga4(prior, "other_paid"), ga4(last, "other_paid")),
        ("GA4 · non_paid (all channels)", "key_event_conversions"): (ga4(prior, "non_paid"), ga4(last, "non_paid")),
    }
    for ch in NON_PAID_CHANNELS:
        pair = (ga4(prior, ch, "channel"), ga4(last, ch, "channel"))
        if pair[0] or pair[1]:
            data[(f"GA4 · non_paid · {ch}", "key_event_conversions")] = pair
    ev = ctx.ledger.new_evidence(
        "ads_ga4_crosscheck", params,
        filters=(f"A = {prior.label()}, B = {last.label()}; Google Ads conversions (all campaigns and SEARCH only) "
                 f"vs GA4 key events split by traffic class and non-paid channel ({TRAFFIC_CLASS_RULE}). GA4 has "
                 "no campaign dimension, so GA4 google / cpc is compared with ALL Google Ads campaigns."),
        sql=sqls,
        calculation="Period sums; % change A→B; gap = Ads % change minus GA4 google_ads_paid % change; daily "
                    "ratio of Ads conversions to GA4 google_ads_paid key events.",
        source_ids={"ads_campaign_daily.row_id": sorted(ids_ads), "ga4_source_medium.row_id": sorted(ids_ga4)},
        row_count=len(ids_ads) + len(ids_ga4),
    )
    t = FactTable(ctx.ledger, ev, "Google Ads conversions vs GA4 key events",
                  ["source", "metric", f"A {prior.short()}", f"B {last.short()}", "change", "% change"])
    changes = {}
    for (src, metric), (ra, rb) in data.items():
        col = "conversions" if src.startswith("Google Ads") else "key_event_conversions"
        va = Decimal((ra or {}).get(col) or 0)
        vb = Decimal((rb or {}).get(col) or 0)
        cells = add_change_cells(t, f"{src} · {metric}", "decimal", va, vb)
        t.add([src, metric, *cells])
        changes[src] = pct_change(va, vb)
        ev.strings.append(src)
    out = evidence_header(ev) | {"table": t.finish()}
    ads_ch, ga4_ch = changes["Google Ads · all campaigns"], changes["GA4 · google_ads_paid (google / cpc)"]
    ev.data = {"ads_pct": ads_ch, "ga4_pct": ga4_ch, "periods": [prior.label(), last.label()]}
    if ads_ch is not None and ga4_ch is not None:
        gap = ctx.ledger.fact(ev, "Ads conversions % change minus GA4 google_ads_paid key events % change",
                              ads_ch - ga4_ch, "pp", signed=True)
        out["gap_pp"] = gap.model_view()
        if abs(ads_ch - ga4_ch) > 5 or (ads_ch > 0) != (ga4_ch > 0):
            msg = (f"Google Ads conversions and GA4 google / cpc key events moved differently between the periods "
                   f"(gap {gap.display}). Reported Ads conversions may be affected by tracking or attribution, or "
                   "GA4 may be measuring differently; do not treat either as ground truth.")
            flag(ev, "ADS_GA4_DIVERGENCE", msg)
            out["flags"] = [msg]
    # Non-paid traffic is not one signal: say which channel moved, and use organic search as the demand proxy.
    np_total = data.get(("GA4 · non_paid (all channels)", "key_event_conversions"))
    if np_total and np_total[0]:
        np_a = Decimal(np_total[0].get("key_event_conversions") or 0)
        np_b = Decimal((np_total[1] or {}).get("key_event_conversions") or 0)
        deltas = {}
        for ch in NON_PAID_CHANNELS:
            pair = data.get((f"GA4 · non_paid · {ch}", "key_event_conversions"))
            if pair:
                deltas[ch] = (Decimal((pair[1] or {}).get("key_event_conversions") or 0)
                              - Decimal((pair[0] or {}).get("key_event_conversions") or 0))
        total_delta = np_b - np_a
        if deltas and total_delta != 0:
            top = max(deltas, key=lambda c: abs(deltas[c]))
            organic = changes.get("GA4 · non_paid · organic_search")
            share = div(deltas[top] * 100, total_delta)
            f_share = ctx.ledger.fact(ev, f"GA4 non-paid key events · {top} share of the non-paid change", share,
                                      "percent")
            org = ("" if organic is None else
                   f" Organic search, the best proxy for underlying demand, changed "
                   f"{ctx.ledger.fact(ev, 'GA4 organic_search key events · % change', organic, 'percent', signed=True).display}.")
            msg = (f"The change in non-paid GA4 key events is driven mainly by {top} ({f_share.display} of the "
                   f"non-paid change).{org} Do not read the non-paid total as a demand signal; name the channel.")
            flag(ev, "NON_PAID_MIX", msg, "info")
            out.setdefault("flags", []).append(msg)
    flag(ev, "GA4_NO_CAMPAIGN_DIMENSION", "GA4 data has no campaign dimension: SEARCH campaigns cannot be "
         "isolated in GA4, so GA4 google / cpc is compared with all Google Ads campaigns.", "info")
    # daily series around the comparison to show when any divergence starts
    days = Period(prior.start, last.end)
    da, sa = aggregate_ads(ctx.db, "ads_campaign_daily", days, ["date"], "", [])
    dg, sg = aggregate_ga4(ctx.db, "ga4_source_medium", days, ["date"], " AND traffic_class = ?", ["google_ads_paid"])
    ev.sql += [sa, sg]
    dt = FactTable(ctx.ledger, ev, "Daily: Google Ads conversions (all campaigns) vs GA4 google_ads_paid key events",
                   ["date", "Ads conversions", "GA4 key events", "Ads / GA4"])
    for k in sorted(set(da) | set(dg)):
        a_ = Decimal((da.get(k) or {}).get("conversions") or 0)
        g_ = Decimal((dg.get(k) or {}).get("key_event_conversions") or 0)
        dt.add([k[0], dt.fact(f"Ads conversions · {k[0]}", a_, "decimal"),
                dt.fact(f"GA4 google_ads_paid key events · {k[0]}", g_, "decimal"),
                dt.fact(f"Ads / GA4 ratio · {k[0]}", div(a_, g_), "ratio")])
        ev.strings.append(k[0])
    out["daily"] = dt.finish()
    return ev, out


def _landing_page_concentration(ctx: ToolContext, ev: Any, out: dict[str, Any], raw: dict[str, Any],
                                lp_changes: list[dict[str, Any]]) -> None:
    """How much of the GA4 paid key-event change sits on the pages a landing-page change touched.

    GA4 counts its own key events, so a Google Ads conversion-counting change does not move it: this is
    evidence about the landing-page change that a tracking change in the same window cannot explain.
    """
    from urllib.parse import urlparse

    pages = {urlparse(v).path or v for e in lp_changes for v in (e["old_value"], e["new_value"]) if v}
    a, b = raw["a"], raw["b"]

    def tot(d: dict, keys: list, col: str) -> Decimal:
        return sum((Decimal((d.get(k) or {}).get(col) or 0) for k in keys), ZERO)

    changed = [k for k in set(a) | set(b) if k[0] in pages]
    others = [k for k in set(a) | set(b) if k[0] not in pages]
    if not changed:
        return
    d_all = tot(b, changed + others, "key_event_conversions") - tot(a, changed + others, "key_event_conversions")
    if d_all == 0:
        return
    d_changed = tot(b, changed, "key_event_conversions") - tot(a, changed, "key_event_conversions")

    def cvr(d: dict, keys: list) -> Decimal | None:
        v = div(tot(d, keys, "key_event_conversions"), tot(d, keys, "sessions"))
        return None if v is None else v * 100

    label = " + ".join(sorted(pages))
    f_share = ctx.ledger.fact(ev, f"GA4 paid key events · share of the change on {label}", div(d_changed * 100, d_all),
                              "percent")
    f_ca = ctx.ledger.fact(ev, f"GA4 paid conversion rate · {label} · A", cvr(a, changed), "percent")
    f_cb = ctx.ledger.fact(ev, f"GA4 paid conversion rate · {label} · B", cvr(b, changed), "percent")
    f_oa = ctx.ledger.fact(ev, "GA4 paid conversion rate · other pages · A", cvr(a, others), "percent")
    f_ob = ctx.ledger.fact(ev, "GA4 paid conversion rate · other pages · B", cvr(b, others), "percent")
    ids = [e["change_event_id"] for e in lp_changes]
    msg = (f"{f_share.display} of the change in GA4 Google Ads-paid key events is on the pages changed by "
           f"{', '.join(ids)} ({label}): their conversion rate went {f_ca.display} → {f_cb.display}, other pages "
           f"{f_oa.display} → {f_ob.display}. GA4 does not see Google Ads conversion-counting changes, so this is "
           "evidence about the landing-page change itself.")
    flag(ev, "LANDING_PAGE_CONCENTRATION", msg, "high", events=ids)
    out["landing_page_change_check"] = {"share_of_change_on_changed_pages": f_share.model_view(),
                                        "changed_pages_cvr": [f_ca.model_view(), f_cb.model_view()],
                                        "other_pages_cvr": [f_oa.model_view(), f_ob.model_view()],
                                        "pages": sorted(pages)}


# ---- one-call playbook --------------------------------------------------------------------------
def investigate_metric_change(
    ctx: ToolContext, client_id: str, metric: str = "cost_per_conversion", campaign_type: str | None = "SEARCH",
    start_date: str | None = None, end_date: str | None = None, compare_start_date: str | None = None,
    compare_end_date: str | None = None,
) -> dict[str, Any]:
    params = {k: v for k, v in locals().items() if k != "ctx" and v is not None}
    try:
        ctx.check(client_id, "investigate_metric_change")
    except PermissionDenied as exc:
        return ctx.refusal(exc, params)
    if metric not in RATIO_METRICS and metric not in ADDITIVE_METRICS or metric in GA4_ONLY:
        raise ToolInputError("investigate_metric_change supports Google Ads metrics: "
                             f"{sorted(set(RATIO_METRICS) | set(ADDITIVE_METRICS) - GA4_ONLY)}")
    prior, last = ctx.periods(start_date, end_date, compare_start_date, compare_end_date)
    steps: dict[str, Any] = {}

    def step(name: str, fn, *args):
        if ctx.emit:
            ctx.emit({"type": "status", "message": f"investigate: {name}"})
        try:
            ev, out = fn(*args)
            steps[name] = out
            return ev, out
        except ToolInputError as exc:
            steps[name] = {"error": str(exc)}
            return None, steps[name]

    def overview():
        where, wp, desc = _filters_sql(campaign_type, None, None)
        m = ["cost", "conversions", "cost_per_conversion", "clicks", "cpc", "conversion_rate"]
        if (campaign_type or "").upper() == "SEARCH":
            m += SEARCH_SHARE_METRICS
        ev, out, _ = metrics_comparison(
            ctx, tool="ads_campaign_metrics", table="ads_campaign_daily", groups=GROUPS_CAMPAIGN,
            group_by="campaign", params={"client_id": client_id, "group_by": "campaign",
                                         "campaign_type": campaign_type, "via": "investigate_metric_change"},
            metrics=m, prior=prior, last=last, where=where, where_params=wp, filter_desc=desc,
            title="Google Ads metrics by campaign")
        return ev, out

    step("1_campaign_metrics", overview)
    dparams = {"client_id": client_id, "metric": metric, "campaign_type": campaign_type,
               "via": "investigate_metric_change"}
    step("2_decompose_by_campaign", _decompose, ctx, dparams | {"segment_by": "campaign"}, metric, "campaign",
         campaign_type, None, None, prior, last)
    step("3_decompose_by_device", _decompose, ctx, dparams | {"segment_by": "device"}, metric, "device",
         campaign_type, None, None, prior, last)
    if (campaign_type or "").upper() == "SEARCH":
        step("4_decompose_by_keyword", _decompose, ctx, dparams | {"segment_by": "keyword"}, metric, "keyword",
             None, None, None, prior, last, 8)
    trend_metric = metric if metric in METRIC_UNITS else "cost_per_conversion"
    step("5_weekly_trend", _weekly_trend, ctx, {"client_id": client_id, "metric": trend_metric,
                                                "campaign_type": campaign_type, "via": "investigate_metric_change"},
         trend_metric, campaign_type, None)

    def changes():
        events = load_change_events(ctx)
        window = [e for e in events if prior.start - timedelta(days=7) <= e["date_local"] <= last.end]
        ev = ctx.ledger.new_evidence(
            "ads_change_history", {"client_id": client_id, "via": "investigate_metric_change"},
            filters=f"ads_change_history; local dates {prior.start - timedelta(days=7)} to {last.end} "
                    f"({ctx.meta.get('timezone')}): the two periods plus one week before",
            sql=["SELECT * FROM ads_change_history ORDER BY timestamp_utc, change_event_id"],
            calculation="Category, campaign mapping, local time and weekday derived in Python; user emails withheld.",
            source_ids={"ads_change_history.change_event_id": [e["change_event_id"] for e in window]},
            row_count=len(window))
        rows = []
        for e in window:
            per = ("B" if last.start <= e["date_local"] <= last.end else
                   "A" if prior.start <= e["date_local"] <= prior.end else "before A")
            rows.append({k: v for k, v in e.items() if k not in ("date_local", "inconsistent_with_previous")}
                        | register_change_event(ctx, ev, e) | {"period": per})
            if e["category"] == "tracking" and prior.start <= e["date_local"] <= last.end:
                flag(ev, "TRACKING_CHANGE_IN_WINDOW",
                     f"{e['change_event_id']} changed conversion tracking ({e['change_type']}: {e['old_value']} → "
                     f"{e['new_value']}) on {e['local_time']}, within the two compared periods (A or B). Reported Ads "
                     "conversions before and after are not like-for-like.", events=[e["change_event_id"]])
            if e["category"] == "landing_page" and prior.start <= e["date_local"] <= last.end:
                flag(ev, "LANDING_PAGE_CHANGE_IN_WINDOW",
                     f"{e['change_event_id']} changed ad final URLs ({e['old_value']} → {e['new_value']}) on "
                     f"{e['local_time']}.", "info", events=[e["change_event_id"]])
        # Tracking changes anywhere in the weekly trend make earlier weeks not like-for-like either.
        weeks = complete_weeks(ctx.data_start, ctx.data_end)
        for e in events:
            if e["category"] == "tracking" and e not in window and weeks and weeks[0].start <= e["date_local"]:
                ev.source_ids["ads_change_history.change_event_id"].append(e["change_event_id"])
                rows.append({k: v for k, v in e.items() if k not in ("date_local", "inconsistent_with_previous")}
                            | register_change_event(ctx, ev, e) | {"period": "earlier (weekly trend only)"})
                flag(ev, "TRACKING_CHANGE_EARLIER",
                     f"{e['change_event_id']} changed conversion tracking ({e['change_type']}: {e['old_value']} → "
                     f"{e['new_value']}) on {e['local_time']}: outside the compared weeks but inside the weekly "
                     "trend, so weeks before and after it are not like-for-like.", events=[e["change_event_id"]])
        bad = [e["change_event_id"] for e in window if e["inconsistent_with_previous"]]
        if bad:
            flag(ev, "CHANGE_HISTORY_INCONSISTENT",
                 f"Change history is internally inconsistent for {', '.join(bad)}: the old value does not match the "
                 "previous change's new value (possible missing or duplicate events).", "info", events=bad)
        out = evidence_header(ev) | {"events": rows, "flags": [f["message"] for f in ev.flags]}
        return ev, out

    _, ch = step("6_change_history", changes)
    # Every change in A, B or the week before A is tested (a change just before A can still act with a lag).
    triggers = [e for e in ch.get("events", []) if e["period"] in ("A", "B", "before A")]
    rank = {c: i for i, c in enumerate(TRIGGER_CATEGORIES)}
    triggers.sort(key=lambda e: (e["period"] == "before A", rank.get(e["category"], len(rank)), e["timestamp_utc"]))
    for e in triggers[:MAX_IMPACT_TESTS]:
        step(f"7_impact_{e['change_event_id']}", _impact, ctx,
             {"client_id": client_id, "change_event_id": e["change_event_id"], "via": "investigate_metric_change"},
             e["change_event_id"], 7)
    step("8_ads_vs_ga4", _crosscheck, ctx, {"client_id": client_id, "via": "investigate_metric_change"}, prior, last)

    def landing():
        where, wp, desc = ga4_filters(["google_ads_paid"], None, None)
        ev, out, raw = ga4_comparison(
            ctx, tool="ga4_landing_page_metrics", table="ga4_landing_page",
            params={"client_id": client_id, "traffic_classes": ["google_ads_paid"], "via": "investigate_metric_change"},
            group_by="landing_page", metrics=["sessions", "key_event_conversions", "conversion_rate"], prior=prior,
            last=last, where=where, where_params=wp, filter_desc=desc,
            title="GA4 landing pages, google_ads_paid traffic only", max_groups=12)
        lp_changes = [e for e in ch.get("events", []) if e["category"] == "landing_page" and e["period"] in ("A", "B")]
        if lp_changes:
            _landing_page_concentration(ctx, ev, out, raw, lp_changes)
        return ev, out

    step("9_ga4_paid_landing_pages", landing)
    all_flags = []
    for ev in ctx.ledger.evidence.values():
        for f in ev.flags:
            item = f"[{ev.id}] {f['code']}: {f['message']}"
            if item not in all_flags and f["severity"] == "high":
                all_flags.append(item)
    return {
        "periods": {"A (comparison)": prior.label(), "B (current)": last.label()},
        "scope": f"campaign_type = {campaign_type or 'all'}; metric = {metric}",
        "mandatory_flags": all_flags,
        "steps": steps,
        "next": ("Label each candidate cause supported / ruled_out / cannot_be_determined from this evidence. "
                 "Cite figures only as [[F#]] handles. Call other tools only for evidence not already here."),
    }


# ---- cause attribution ---------------------------------------------------------------------------
# Which part of a campaign's contribution each kind of change acts through. Fixed rules, so the same
# evidence always gives the same split; the model only chooses which change events are candidate causes.
CATEGORY_EFFECTS = {
    "bidding": ("click_volume", "cpc", "conversion_rate"),  # how many clicks, what they cost, which ones
    "budget": ("click_volume",),
    "keyword": ("click_volume",),
    "status": ("click_volume", "cpc", "conversion_rate"),
    "landing_page": ("conversion_rate",),
    "ad": ("conversion_rate",),
    "tracking": ("conversion_rate",),  # changes how conversions are counted
    "uncategorised": ("click_volume", "cpc", "conversion_rate"),
}
EFFECT_LABELS = {"click_volume": "click volume", "cpc": "CPC", "conversion_rate": "conversion rate", "all": "all"}


def _d(v: Any) -> Decimal:
    return Decimal(str(v))


def _counterfactual(data: dict[str, Any], cells: set[tuple[str, str]]) -> Decimal | None:
    """Metric change removed if only these cells are put back to period A (one change undone at a time)."""
    segs, scale = data["segments"], _d(data.get("scale", 1))
    if data["kind"] != "ratio":
        return sum((_d(segs[s]["all"]) for s, _ in cells), ZERO)
    num, den = ZERO, ZERO
    for name, v in segs.items():
        effs = {e for s, e in cells if s == name}
        if not effs:
            num, den = num + _d(v["num_b"]), den + _d(v["den_b"])
            continue
        if "all" in effs:
            num, den = num + _d(v["num_a"]), den + _d(v["den_a"])
            continue
        ca, cb = _d(v["clicks_a"]), _d(v["clicks_b"])
        if ca == 0 or cb == 0:
            return None
        clicks = ca if "click_volume" in effs else cb
        cpc = _d(v["num_a"]) / ca if "cpc" in effs else _d(v["num_b"]) / cb
        cvr = _d(v["den_a"]) / ca if "conversion_rate" in effs else _d(v["den_b"]) / cb
        num, den = num + clicks * cpc, den + clicks * cvr
    if den == 0:
        return None
    return _d(data["value_b"]) - num / den * scale


def _tracking_gap_effect(ctx: ToolContext, src: Any) -> Decimal | None:
    """How much of a cost-per-conversion change disappears if Google Ads conversions had moved like GA4
    Google Ads-paid key events over the same weeks: a measured size for a conversion-counting change."""
    if src.data.get("metric") != "cost_per_conversion":
        return None
    for ev in reversed(list(ctx.ledger.evidence.values())):
        d = ev.data if ev.tool == "ads_ga4_crosscheck" else {}
        if d.get("ads_pct") is not None and d.get("ga4_pct") is not None and all(p in src.filters for p in d["periods"]):
            factor = (1 + _d(d["ga4_pct"]) / 100) / (1 + _d(d["ads_pct"]) / 100)
            value_b = _d(src.data["value_b"])
            return value_b - value_b / factor
    return None


def attribute_causes(
    ctx: ToolContext, client_id: str, decomposition_evidence_id: str, change_event_ids: list[str],
) -> dict[str, Any]:
    """Contributions BY CAUSE that add up to the total change, with an explicit "not explained" row.

    For each change event, code picks the decomposition cells it can act through (CATEGORY_EFFECTS, on the
    campaign it changed, or on every campaign for an account-wide tracking change). A cell claimed by two
    events is shown as shared: the data cannot split it. A second method (undo only that change) is shown
    next to each cause, because attribution depends on the method.
    """
    params = {"client_id": client_id, "decomposition_evidence_id": decomposition_evidence_id,
              "change_event_ids": change_event_ids}
    try:
        ctx.check(client_id, "attribute_causes")
    except PermissionDenied as exc:
        return ctx.refusal(exc, params)
    src = ctx.ledger.evidence.get(decomposition_evidence_id)
    if src is None or src.tool != "decompose_metric_change" or not src.data.get("segments"):
        raise ToolInputError(f"{decomposition_evidence_id} is not a decompose_metric_change result in this "
                             "conversation (use the by-campaign one)")
    data, segs = src.data, src.data["segments"]
    with_factors = bool(data.get("factors")) and all("cpc" in v for v in segs.values())
    events = {e["change_event_id"]: e for e in load_change_events(ctx)}
    claims: dict[tuple[str, str], list[str]] = {}
    notes: list[str] = []
    for cid in dict.fromkeys(change_event_ids):
        e = events.get(cid)
        if e is None:
            raise ToolInputError(f"{cid!r} is not in this client's change history")
        targets = [e["campaign"]] if e["campaign"] else (list(segs) if e["category"] == "tracking" else [])
        hits = [t for t in targets if t in segs]
        if not hits:
            notes.append(f"{cid} ({e['category']}) acts on {e['campaign'] or e['campaign_match']}, which is not a "
                         f"segment of {decomposition_evidence_id}; nothing attributed to it.")
            continue
        effects = CATEGORY_EFFECTS.get(e["category"], CATEGORY_EFFECTS["uncategorised"]) if with_factors else ("all",)
        for seg in hits:
            for eff in effects:
                v = _d(segs[seg][eff if with_factors else "all"])
                if v * _d(data["total"]) < 0:  # moved against the overall change: not credited to the cause
                    notes.append(f"{cid}: {seg} · {EFFECT_LABELS[eff if with_factors else 'all']} moved the other "
                                 "way, so it is not credited to this change (it stays in 'not explained').")
                    continue
                claims.setdefault((seg, eff), []).append(cid)
    groups: dict[tuple[str, ...], list[tuple[str, str]]] = {}
    for cell, ids in claims.items():
        groups.setdefault(tuple(sorted(ids)), []).append(cell)
    total = _d(data["total"])
    unit = data["unit"]
    ev = ctx.ledger.new_evidence(
        "attribute_causes", params,
        filters=f"cells of {decomposition_evidence_id} ({src.filters})",
        calculation=("ASSUMPTION: each kind of change acts through fixed parts of its campaign's contribution ("
                     + "; ".join(f"{cat}: {', '.join(EFFECT_LABELS[e] for e in effs)}"
                                 for cat, effs in CATEGORY_EFFECTS.items())
                     + "; tracking on every campaign). Under that assumption, "
                     "contribution = sum of those cells of the exact midpoint split, and not explained = total "
                     "change minus all attributed cells, so the rows add up to the total. Cells claimed by two "
                     "changes are shown as shared; a cell that moved against the overall change is never credited. "
                     "Second estimate: for a conversion-tracking change, measured from the data as the change in "
                     "the metric if Google Ads conversions had moved like GA4 Google Ads-paid key events (GA4 does "
                     "not see Ads counting changes); for other changes, only that change's cells put back to "
                     "period A (same assumption, different arithmetic). Second estimates do not add up. Week B "
                     "is not split into days before and after each change."),
        source_ids=dict(src.source_ids), row_count=src.row_count,
        data={"change_event_ids": list(change_event_ids)},
    )
    metric = data.get("metric", "the metric")
    t = FactTable(ctx.ledger, ev, f"Change in {metric} by cause (from {decomposition_evidence_id})",
                  ["cause", "assumed to act through", "contribution", "share of change", "second estimate"])
    gap = _tracking_gap_effect(ctx, src)
    rows: list[tuple[str, Decimal]] = []
    by_cause: dict[str, Any] = {}
    for ids, cells in sorted(groups.items()):
        value = sum((_d(segs[s][eff if with_factors else "all"]) for s, eff in cells), ZERO)
        name = ids[0] if len(ids) == 1 else "Shared by " + " + ".join(ids) + " (cannot be split)"
        if len(ids) == 1:
            e = events[ids[0]]
            name = f"{ids[0]} ({e['category']}, {e['resource_name']})"
        where = ", ".join(f"{s} · {EFFECT_LABELS[eff]}" for s, eff in sorted(cells))
        tracking_only = len(ids) == 1 and events[ids[0]]["category"] == "tracking" and gap is not None
        cf = gap if tracking_only else _counterfactual(data, set(cells))
        how = "if Ads conversions had moved like GA4" if tracking_only else "if only it is undone"
        cf_fact = cf_cell = None
        if cf is not None:
            cf_fact = t.fact(f"{name} · contribution {how}", cf, unit, signed=True, dp=2)
            cf_cell = t.fact(f"{name} · share of the change {how}", div(cf * 100, total), "percent", dp=0)
        cfact = t.fact(f"{name} · contribution to the change (attribute_causes)", value, unit, signed=True, dp=2)
        sfact = t.fact(f"{name} · share of the change (attribute_causes)", div(value * 100, total), "percent", dp=0)
        t.add([name, where, cfact, sfact, cf_cell or "n/a"])
        rows.append((name, value))
        by_cause[" + ".join(ids)] = {"contribution": cfact.model_view(), "share": sfact.model_view(),
                                     **({"contribution_if_only_this_undone": cf_fact.model_view(),
                                         "share_if_only_this_undone": cf_cell.model_view()} if cf_cell else {})}
        ev.strings.append(name)
    unexplained = total - sum((v for _, v in rows), ZERO)
    uf = t.fact("not explained by any listed change · contribution", unexplained, unit, signed=True, dp=2)
    us = t.fact("not explained by any listed change · share of the change", div(unexplained * 100, total), "percent",
                dp=0)
    t.add(["Not explained by any listed change", "everything else", uf, us, ""])
    _, _, remainder = rounded_parts([v for _, v in rows] + [unexplained], total, 2)
    t.add(["Rounding remainder (display only)", "", t.fact("attribution · rounding remainder", remainder, unit,
                                                           signed=True, dp=2), "", ""])
    t.add(["TOTAL CHANGE", "", t.fact("attribution · total change", total, unit, signed=True, dp=2), "100%", ""])
    ev.notes += notes
    by_cause["not explained"] = {"contribution": uf.model_view(), "share": us.model_view()}
    return evidence_header(ev) | {
        "by_cause": by_cause, "table": t.finish(), "notes": notes,
        "note": "Shares rest on the stated assumption about how each kind of change acts; call them approximate "
                "and say so. Cite these handles in each cause's `contribution`; this table is shown automatically.",
    }
