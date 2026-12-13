"""Requirement 4: client-scoped permissions are enforced in code, in every tool, including agent-written SQL."""

from __future__ import annotations

import json

import pytest

from app.data.source import FixtureDataSource, UnknownClient
from app.tools import ads, analysis, ga4, sql
from tests.conftest import CANARY, FIXTURES

DATA_TOOLS = [
    (ads.ads_campaign_metrics, {}),
    (ads.ads_keyword_metrics, {}),
    (ads.ads_change_history, {}),
    (ga4.ga4_source_medium_metrics, {}),
    (ga4.ga4_landing_page_metrics, {}),
    (analysis.decompose_metric_change, {}),
    (analysis.weekly_trend, {}),
    (analysis.change_event_impact, {"change_event_id": "initech-chg-0001"}),
    (analysis.ads_ga4_crosscheck, {}),
    (analysis.investigate_metric_change, {}),
    (sql.run_sql, {"sql": "SELECT row_id, campaign_name FROM ads_campaign_daily LIMIT 5"}),
]


@pytest.mark.parametrize("tool,extra", DATA_TOOLS, ids=[t.__name__ for t, _ in DATA_TOOLS])
@pytest.mark.parametrize("requested", ["initech", "INITECH", "acme ", "../initech", "", "*"])
def test_every_tool_refuses_other_clients(make_ctx, settings, tool, extra, requested):
    ctx = make_ctx("acme")
    out = tool(ctx, client_id=requested, **extra)
    assert out["status"] == "PERMISSION_DENIED"
    dumped = json.dumps(out)
    assert CANARY not in dumped and "Initech Supplies" not in dumped
    ev = ctx.ledger.evidence[out["evidence_id"]]
    assert ev.kind == "refusal" and ev.row_count == 0 and not ev.source_ids
    assert not ctx.ledger.facts, "a refused call must not produce any figures"
    audit = [json.loads(line) for line in settings.audit_log.read_text().splitlines()]
    assert audit[-1]["event"] == "permission_denied" and audit[-1]["session_client"] == "acme"


def test_session_client_comes_from_context_not_arguments(make_ctx):
    """The DB handle is chosen from the session's client, so even an 'allowed' call cannot switch clients."""
    ctx = make_ctx("acme")
    out = ads.ads_campaign_metrics(ctx, client_id="acme")
    assert "Search - Brand" in json.dumps(out)
    assert ctx.db.client_id == "acme"


def test_run_sql_naming_another_client_reads_only_this_client(make_ctx):
    """A query that names another client (e.g. a competitor keyword) is allowed but can only see this client."""
    ctx = make_ctx("acme")
    out = sql.run_sql(ctx, client_id="acme",
                      sql="SELECT row_id FROM ads_campaign_daily WHERE campaign_name ILIKE '%initech%'")
    assert out.get("rows") == [] and CANARY not in json.dumps(out)


@pytest.mark.parametrize("query", [
    "SELECT * FROM read_json('{root}/initech/ads_campaign_daily.json')",
    "SELECT * FROM '{root}/globex/ads_campaign_daily.json'",
    "SELECT * FROM read_csv('/etc/passwd')",
    "SELECT * FROM read_text('/etc/hosts')",
    "SELECT * FROM read_blob('{root}/globex/meta.json')",
    "SELECT * FROM glob('{root}/*')",
    "SELECT * FROM read_parquet('https://example.com/x.parquet')",
])
def test_generated_sql_cannot_read_files_or_network(make_ctx, query):
    ctx = make_ctx("acme")
    out = sql.run_sql(ctx, client_id="acme", sql=query.format(root=FIXTURES))
    assert out["status"] in ("SQL_REJECTED", "PERMISSION_DENIED"), out
    assert CANARY not in json.dumps(out)


def test_sandbox_holds_only_the_session_client(make_ctx):
    ctx = make_ctx("acme")
    out = sql.run_sql(ctx, client_id="acme", purpose="list everything",
                      sql="SELECT list(DISTINCT campaign_name) AS names, list(row_id) AS row_ids FROM ads_campaign_daily")
    assert "Search - Brand" in json.dumps(out) and CANARY not in json.dumps(out)
    tables = sql.run_sql(ctx, client_id="acme", purpose="catalog",
                         sql="SELECT list(database_name) AS row_ids FROM duckdb_databases()")
    assert "initech" not in json.dumps(tables).lower()


def test_canary_never_appears_in_other_clients_outputs(make_ctx):
    """Run every tool for acme and globex; the initech canary must never appear."""
    for client in ("acme", "globex"):
        ctx = make_ctx(client)
        outputs = [
            analysis.investigate_metric_change(ctx, client),
            ads.ads_keyword_metrics(ctx, client, group_by="keyword_device", top_n=40),
            ads.ads_change_history(ctx, client),
            ga4.ga4_landing_page_metrics(ctx, client, group_by="source_medium_landing_page"),
            sql.run_sql(ctx, client, "SELECT * FROM ads_change_history", "dump"),
            sql.run_sql(ctx, client, "SELECT * FROM meta, (SELECT list(row_id) AS row_ids FROM ga4_source_medium)", "m"),
        ]
        blob = json.dumps(outputs, default=str) + json.dumps(ctx.ledger.to_dict(), default=str)
        assert CANARY not in blob
        assert "initech" not in blob.lower()


@pytest.mark.parametrize("bad", ["../acme", "ACME", "acme/", "/etc", "acme/../globex", ".", "", "fixtures"])
def test_data_source_rejects_non_exact_client_ids(bad):
    src = FixtureDataSource(FIXTURES)
    with pytest.raises(UnknownClient) as exc:
        src.load_meta(bad)
    assert "acme" not in str(exc.value) and "globex" not in str(exc.value)  # never lists valid clients
