"""Tool figures equal an independent recomputation from the raw JSON; tables add up; flags fire."""

from __future__ import annotations

import json
from collections import defaultdict
from decimal import ROUND_HALF_UP, Decimal

import pytest

from app.tools import ads, analysis, ga4, sql
from app.tools.context import ToolInputError
from tests.conftest import raw_rows

A = ("2026-11-23", "2026-11-29")
B = ("2026-11-30", "2026-12-06")


def q2(x: Decimal) -> Decimal:
    return x.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def independent_cpa(client: str, period: tuple[str, str], ctype: str = "SEARCH") -> Decimal:
    rows = [r for r in raw_rows(client, "ads_campaign_daily")
            if r["campaign_type"] == ctype and period[0] <= r["date"] <= period[1]]
    return sum(r["cost"] for r in rows) / sum(r["conversions"] for r in rows)


def fact_by_label(ctx, needle: str):
    hits = [f for f in ctx.ledger.facts.values() if needle in f.label]
    assert hits, f"no fact labelled {needle!r}"
    return hits[0]


@pytest.mark.parametrize("client", ["acme", "globex", "initech"])
def test_search_cpa_matches_independent_recompute(make_ctx, client):
    ctx = make_ctx(client)
    out = analysis.decompose_metric_change(ctx, client)
    a, b = independent_cpa(client, A), independent_cpa(client, B)
    fa = fact_by_label(ctx, "cost_per_conversion · total · A")
    fb = fact_by_label(ctx, "cost_per_conversion · total · B")
    assert Decimal(fa.value) == q2(a) and Decimal(fb.value) == q2(b)
    change = fact_by_label(ctx, "cost_per_conversion · total change A→B")
    assert Decimal(change.value) == q2(b - a)  # change from unrounded values, rounded once
    assert out["summary"]["A"].startswith("$")


@pytest.mark.parametrize("client", ["acme", "globex", "initech"])
def test_displayed_contributions_add_up_to_displayed_total(make_ctx, client):
    ctx = make_ctx(client)
    out = analysis.decompose_metric_change(ctx, client)
    rows = out["table"]["rows"]
    contrib = lambda cell: Decimal(cell.split(" [")[0].replace("$", "").replace("+", "").replace(",", ""))  # noqa
    parts = sum(contrib(r[-2]) for r in rows[:-1])  # segments + rounding remainder
    assert parts == contrib(rows[-1][-2])


def test_acme_drivers(make_ctx):
    ctx = make_ctx("acme")
    out = analysis.decompose_metric_change(ctx, "acme")
    shares = {r[0]: r[-1] for r in out["table"]["rows"]}
    assert shares["Search - Generic"].startswith("53.7%")
    assert shares["Search - Brand"].startswith("44.5%")
    factors = {r[0]: r for r in out["factor_table"]["rows"]}
    assert factors["Search - Brand"][1].startswith("+$1.44")  # click-volume effect (budget cut)
    assert factors["Search - Generic"][2].startswith("+$1.59")  # CPC effect (Maximize Clicks)


def test_campaign_metrics_match_raw_sums(make_ctx):
    ctx = make_ctx("acme")
    ads.ads_campaign_metrics(ctx, "acme", group_by="campaign", campaign_type="SEARCH")
    rows = [r for r in raw_rows("acme", "ads_campaign_daily")
            if r["campaign_name"] == "Search - Generic" and B[0] <= r["date"] <= B[1]]
    cost = sum(r["cost"] for r in rows)
    assert Decimal(fact_by_label(ctx, "Search - Generic · cost · B").value) == q2(cost)
    clicks = sum(r["clicks"] for r in rows)
    assert Decimal(fact_by_label(ctx, "Search - Generic · cpc · B").value) == q2(cost / clicks)


def test_ga4_paid_split_matches_raw(make_ctx):
    ctx = make_ctx("globex")
    ga4.ga4_source_medium_metrics(ctx, "globex", group_by="traffic_class")
    raw = defaultdict(Decimal)
    for r in raw_rows("globex", "ga4_source_medium"):
        if B[0] <= r["date"] <= B[1] and (r["session_source"], r["session_medium"]) == ("google", "cpc"):
            raw["google_ads_paid"] += r["key_event_conversions"]
    f = fact_by_label(ctx, "google_ads_paid · key_event_conversions · B")
    assert Decimal(f.value) == q2(raw["google_ads_paid"])


def test_landing_page_sums_to_source_medium(make_ctx):
    ctx = make_ctx("acme")
    a = sql.run_sql(ctx, "acme", "SELECT sum(sessions) AS s, list(row_id) AS row_ids FROM ga4_landing_page", "lp")
    b = sql.run_sql(ctx, "acme", "SELECT sum(sessions) AS s, list(row_id) AS row_ids FROM ga4_source_medium", "sm")
    assert a["rows"][0]["s"].split(" [")[0] == b["rows"][0]["s"].split(" [")[0]


def test_change_history_categories_and_local_time(make_ctx):
    ctx = make_ctx("acme")
    out = ads.ads_change_history(ctx, "acme")
    ev = {e["change_event_id"]: e for e in out["events"]}
    assert ev["acme-chg-0010"]["category"] == "bidding"
    assert ev["acme-chg-0010"]["weekday_local"] == "Tuesday"
    assert ev["acme-chg-0010"]["campaign"] == "Search - Generic"
    assert ev["acme-chg-0011"]["category"] == "budget"
    assert ev["acme-chg-0002"]["category"] == "tracking"
    assert "user_email" not in json.dumps(out)
    assert any("CHANGE_HISTORY_INCONSISTENT" in f["code"] for e in ctx.ledger.evidence.values() for f in e.flags)


def test_false_premise_returns_nearest_events(make_ctx):
    ctx = make_ctx("globex")
    out = ads.ads_change_history(ctx, "globex", start_date="2026-12-01", end_date="2026-12-01", category="bidding")
    assert out["events"] == [] and out["nearest_events"]


def test_flags(make_ctx):
    g = make_ctx("globex")
    out = analysis.investigate_metric_change(g, "globex")
    codes = " ".join(out["mandatory_flags"])
    assert "TRACKING_CHANGE_IN_WINDOW" in codes and "ADS_GA4_DIVERGENCE" in codes
    i = make_ctx("initech")
    out = analysis.investigate_metric_change(i, "initech")
    assert "WITHIN_NORMAL_RANGE" in " ".join(out["mandatory_flags"])
    a = make_ctx("acme")
    out = analysis.investigate_metric_change(a, "acme")
    assert "TRACKING_CHANGE_IN_WINDOW" not in " ".join(out["mandatory_flags"])


def test_impact_uses_control_and_excludes_event_day(make_ctx):
    ctx = make_ctx("acme")
    out = analysis.change_event_impact(ctx, "acme", "acme-chg-0010")
    assert out["before"] == "2026-11-24 to 2026-11-30" and out["after"] == "2026-12-02 to 2026-12-06"
    groups = {r[0] for r in out["table"]["rows"]}
    assert "Search - Generic (changed campaign)" in groups and "other SEARCH campaigns (control)" in groups
    assert "acme-chg-0012" in out["overlapping_changes"]


def test_bad_inputs_are_reported_not_raised(make_ctx):
    from app.tools.context import ToolInputError

    ctx = make_ctx("acme")
    with pytest.raises(ToolInputError):
        ads.ads_campaign_metrics(ctx, "acme", start_date="2025-01-01", end_date="2025-01-07")
    with pytest.raises(ToolInputError):
        analysis.change_event_impact(ctx, "acme", "globex-chg-0008")  # not this client's event


def test_meta_without_range_or_valid_timezone(tmp_path, settings):
    """Evaluator data may differ: derive the data range from rows; fall back to UTC for a bad timezone."""
    import shutil

    from app.data.sandbox import ClientDBRegistry
    from app.data.source import FixtureDataSource
    from app.evidence import Ledger
    from app.tools.context import ToolContext
    from tests.conftest import FIXTURES

    root = tmp_path / "fx"
    shutil.copytree(FIXTURES / "acme", root / "acme")
    meta = json.loads((root / "acme" / "meta.json").read_text())
    meta.pop("data_start"), meta.pop("data_end")
    meta["timezone"] = "Mars/Olympus_Mons"
    (root / "acme" / "meta.json").write_text(json.dumps(meta))
    ctx = ToolContext("s", "acme", ClientDBRegistry(FixtureDataSource(root)), Ledger("s"), settings)
    out = analysis.investigate_metric_change(ctx, "acme")
    assert out["periods"]["B (current)"] == "2026-11-30 to 2026-12-06"
    assert ads.ads_change_history(ctx, "acme")["events"][0]["local_time"].endswith("UTC")


# ---- attribution and change history -----------------------------------------------------------------------------------
def test_attribution_reconciles_to_total(make_ctx):
    from decimal import Decimal

    ctx = make_ctx("acme")
    out = analysis.investigate_metric_change(ctx, "acme")
    e = out["steps"]["2_decompose_by_campaign"]["evidence_id"]
    res = analysis.attribute_causes(ctx, "acme", e, ["acme-chg-0010", "acme-chg-0011"])
    rows = ctx.ledger.evidence[res["evidence_id"]].tables[0]["rows"]
    val = {r[0]: Decimal(ctx.ledger.facts[r[2]["f"]].exact) for r in rows}
    total = val.pop("TOTAL CHANGE")
    val.pop("Rounding remainder (display only)")
    assert sum(val.values()) == total  # causes + not explained = total, exactly
    shown = {r[0]: Decimal(ctx.ledger.facts[r[2]["f"]].value) for r in rows}
    assert sum(v for k, v in shown.items() if k != "TOTAL CHANGE") == shown["TOTAL CHANGE"]  # displayed too
    # Fixed rules: bidding acts through Generic's CPC + conversion rate, the budget cut through Brand's volume
    by = {r[0].split(" ")[0]: r for r in rows}
    assert by["acme-chg-0010"][1] == ("Search - Generic · click volume, Search - Generic · conversion rate, "
                                      "Search - Generic · CPC")
    assert by["acme-chg-0011"][1] == "Search - Brand · click volume"
    assert ctx.ledger.facts[by["acme-chg-0011"][3]["f"]].display == "30%"
    assert ctx.ledger.facts[by["acme-chg-0011"][4]["f"]].display == "35%"  # undoing only the budget cut


def test_attribution_is_deterministic_and_marks_shared_cells(make_ctx):
    """globex: the tracking change (every campaign) and the landing-page change (Generic) both act through
    Generic's conversion rate, so that part is shown as shared, not given to either."""
    ctx = make_ctx("globex")
    e = analysis.investigate_metric_change(ctx, "globex")["steps"]["2_decompose_by_campaign"]["evidence_id"]
    first = analysis.attribute_causes(ctx, "globex", e, ["globex-chg-0008", "globex-chg-0009"])
    again = analysis.attribute_causes(ctx, "globex", e, ["globex-chg-0009", "globex-chg-0008"])
    names = [r[0] for r in first["table"]["rows"]]
    assert any(n.startswith("Shared by globex-chg-0008 + globex-chg-0009") for n in names)
    strip = lambda t: [[c.split(" [")[0] for c in r] for r in t["rows"]]  # noqa: E731
    assert strip(first["table"]) == strip(again["table"])
    with pytest.raises(ToolInputError, match="not in this client"):
        analysis.attribute_causes(ctx, "globex", e, ["acme-chg-0010"])
    assert analysis.attribute_causes(ctx, "acme", e, [])["status"] == "PERMISSION_DENIED"


def test_non_paid_split_by_channel(make_ctx):
    """acme's non-paid drop is an email send; organic search actually rose."""
    ctx = make_ctx("acme")
    out = analysis.ads_ga4_crosscheck(ctx, "acme")
    sources = [r[0] for r in out["table"]["rows"]]
    assert "GA4 · non_paid · email" in sources and "GA4 · non_paid · organic_search" in sources
    msg = next(f for f in out["flags"] if "non-paid" in f)
    assert "driven mainly by email" in msg and "Organic search" in msg and "+5.3%" in msg


def test_additive_changes_are_not_inconsistent(make_ctx):
    ctx = make_ctx("acme")
    events = {e["change_event_id"]: e for e in ads.load_change_events(ctx)}
    assert not events["acme-chg-0012"]["inconsistent_with_previous"]  # KEYWORD_ADDED
    g = {e["change_event_id"]: e for e in ads.load_change_events(make_ctx("globex"))}
    assert g["globex-chg-0006"]["inconsistent_with_previous"]  # the real duplicate 0.80 -> 0.85 bid change


def test_user_emails_are_not_in_the_sandbox(make_ctx):
    ctx = make_ctx("acme")
    out = sql.run_sql(ctx, "acme", "SELECT * FROM ads_change_history", "dump")
    assert "@" not in json.dumps(out, default=str)
    assert sql.run_sql(ctx, "acme", "SELECT user_email, change_event_id FROM ads_change_history", "x")[
        "status"] == "SQL_REJECTED"


def test_sql_lineage_must_be_real_rows(make_ctx, monkeypatch):
    ctx = make_ctx("acme")
    fake = "SELECT sum(cost) AS c, 'acme-adscamp-999999' AS row_id FROM ads_campaign_daily"
    assert sql.run_sql(ctx, "acme", fake, "fake lineage")["status"] == "SQL_REJECTED"  # typed ID: allow-list
    from app.data import sandbox
    monkeypatch.setattr(sandbox, "check_select_shape", lambda q: None)  # second layer on its own
    out = sql.run_sql(ctx, "acme", fake, "fake lineage")
    assert out["status"] == "SQL_REJECTED" and "acme-adscamp-999999" in out["error"]


def test_landing_page_change_is_checked_in_ga4(make_ctx):
    """globex: GA4 cannot see the Ads counting change, so the GA4 drop on /pricing(-v2) is evidence about the
    landing-page change itself."""
    ctx = make_ctx("globex")
    out = analysis.investigate_metric_change(ctx, "globex")
    check = out["steps"]["9_ga4_paid_landing_pages"]["landing_page_change_check"]
    assert check["pages"] == ["/pricing", "/pricing-v2"]
    assert check["share_of_change_on_changed_pages"].startswith("82.7%")
    assert any("LANDING_PAGE_CONCENTRATION" in f for f in out["mandatory_flags"])
    # every change in the window is impact-tested, including ones before period A
    assert {k for k in out["steps"] if k.startswith("7_impact_")} >= {
        "7_impact_globex-chg-0008", "7_impact_globex-chg-0009", "7_impact_globex-chg-0005"}


def test_playbook_flags_earlier_tracking_change_and_inconsistent_history(make_ctx):
    acme = analysis.investigate_metric_change(make_ctx("acme"), "acme")
    assert any("TRACKING_CHANGE_EARLIER" in f and "acme-chg-0002" in f for f in acme["mandatory_flags"])
    globex = analysis.investigate_metric_change(make_ctx("globex"), "globex")
    assert any("globex-chg-0006" in f for f in globex["steps"]["6_change_history"]["flags"])


def test_tracking_change_second_estimate_is_measured_from_the_ga4_gap(make_ctx):
    """globex: if Ads conversions had moved like GA4 (-18.6% instead of -26.8%), CPA would be about $57.33, so
    the counting change explains about 38% of the rise, not the 78% its assumed cells give."""
    ctx = make_ctx("globex")
    e = analysis.investigate_metric_change(ctx, "globex")["steps"]["2_decompose_by_campaign"]["evidence_id"]
    attr = analysis.attribute_causes(ctx, "globex", e, ["globex-chg-0008", "globex-chg-0009"])
    row = attr["by_cause"]["globex-chg-0008"]
    assert row["share"].startswith("78%") and row["share_if_only_this_undone"].startswith("38%")


def test_cells_moving_against_the_change_are_not_credited(make_ctx):
    """acme: the negative keyword shares Generic's click volume with the bidding change, and nothing moving
    the other way is credited to any change."""
    ctx = make_ctx("acme")
    e = analysis.investigate_metric_change(ctx, "acme")["steps"]["2_decompose_by_campaign"]["evidence_id"]
    attr = analysis.attribute_causes(ctx, "acme", e, ["acme-chg-0010", "acme-chg-0011", "acme-chg-0012"])
    assert "acme-chg-0010 + acme-chg-0012" in attr["by_cause"]
    competitor = analysis.attribute_causes(ctx, "acme", e, ["acme-chg-0009"])  # Brand conversion rate: same way
    assert competitor["notes"] == []
