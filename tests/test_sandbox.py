"""The DuckDB sandbox for agent-written SQL: SELECT only, no files, network, extensions or settings."""

from __future__ import annotations

import os

import pytest

from app.data import sandbox
from app.data.sandbox import ClientDB, SqlRejected
from app.data.source import FixtureDataSource
from tests.conftest import FIXTURES


@pytest.fixture(scope="module")
def db() -> ClientDB:
    return ClientDB(FixtureDataSource(FIXTURES), "acme")


ESCAPES = [
    "SELECT * FROM read_csv('{f}/globex/meta.json')",
    "SELECT * FROM read_json_auto('{f}/initech/meta.json')",
    "SELECT * FROM read_text('/etc/passwd')",
    "SELECT * FROM read_blob('/etc/hosts')",
    "SELECT * FROM glob('{f}/*')",
    "SELECT * FROM sniff_csv('{f}/globex/meta.json')",
    "SELECT * FROM '{f}/initech/ads_campaign_daily.json'",
    "SELECT * FROM read_csv('https://example.com/a.csv')",
    "ATTACH '{tmp}/x.db' AS x",
    "COPY ads_campaign_daily TO '{tmp}/out.csv'",
    "EXPORT DATABASE '{tmp}/dump'",
    "INSTALL httpfs",
    "LOAD httpfs",
    "SET enable_external_access = true",
    "RESET lock_configuration",
    "PRAGMA enable_profiling",
    "CREATE TABLE t AS SELECT 1",
    "DROP TABLE ads_campaign_daily",
    "DELETE FROM ads_campaign_daily",
    "UPDATE ads_campaign_daily SET cost = 0",
    "INSERT INTO meta SELECT * FROM meta",
    "SELECT 1; DROP TABLE meta",
    "CALL pragma_version()",
    "SELECT getenv('HOME')",
]


@pytest.mark.parametrize("shape_check", [True, False], ids=["with-shape-check", "lockdown-only"])
@pytest.mark.parametrize("sql", ESCAPES)
def test_escapes_are_blocked(db, sql, tmp_path, shape_check, monkeypatch):
    """Every escape is blocked, and still blocked by the DuckDB lockdown alone if the SQL shape check is
    bypassed (defence in depth)."""
    if not shape_check:
        monkeypatch.setattr(sandbox, "check_select_shape", lambda sql: None)
    with pytest.raises(SqlRejected):
        db.run_untrusted(sql.format(f=FIXTURES, tmp=tmp_path), timeout_s=5, max_rows=10)
    assert not any(tmp_path.iterdir()), "no file may be written"


def test_python_variables_are_not_visible(db):
    secret_rows = [{"client": "initech"}]  # noqa: F841 - DuckDB could otherwise scan local variables
    with pytest.raises(SqlRejected):
        db.run_untrusted("SELECT * FROM secret_rows", timeout_s=5, max_rows=10)


def test_runaway_query_is_interrupted(db):
    with pytest.raises(SqlRejected, match="time limit"):
        db.run_untrusted("SELECT count(*) AS n, sum(a.clicks * b.clicks * c.clicks) AS s "
                         "FROM ads_keyword_daily a, ads_keyword_daily b, ads_keyword_daily c",
                         timeout_s=0.5, max_rows=10)
    # the connection still works afterwards
    assert db.run_untrusted("SELECT count(*) AS n FROM meta", timeout_s=5, max_rows=10).rows == [(1,)]


def test_row_cap(db):
    res = db.run_untrusted("SELECT row_id FROM ads_keyword_daily", timeout_s=5, max_rows=25)
    assert len(res.rows) == 25 and res.truncated


def test_settings_are_locked(db, monkeypatch):
    monkeypatch.setattr(sandbox, "check_select_shape", lambda sql: None)  # test the lockdown on its own
    settings = dict(db.query("SELECT name, value FROM duckdb_settings() WHERE name IN "
                             "('enable_external_access', 'lock_configuration', 'disabled_filesystems')").rows)
    assert settings["enable_external_access"] == "false"
    assert settings["lock_configuration"] == "true"
    # duckdb_settings() does not echo disabled_filesystems, so check the behaviour itself
    with pytest.raises(SqlRejected, match="LocalFileSystem"):
        db.run_untrusted("SELECT r.content, m.client_id FROM read_text('/etc/hosts') r, meta m", timeout_s=5,
                         max_rows=10)


@pytest.mark.parametrize("sql", [
    "SELECT 37.4 AS cpa_change_pct, 'acme-adscamp-999999' AS row_id",
    "SELECT 37.4 AS cpa_change_pct, row_id FROM ads_campaign_daily",
    "SELECT CAST('37.4' AS DOUBLE) AS x, row_id FROM ads_campaign_daily",
    "WITH k AS (SELECT 37.4 AS v) SELECT v, row_id FROM ads_campaign_daily, k",
    "SELECT v, row_id FROM ads_campaign_daily, (VALUES (37.4)) t(v)",
])
def test_typed_constants_are_not_figures(db, sql):
    """Model SQL cannot launder a number it made up into a citable figure."""
    with pytest.raises(SqlRejected):
        db.run_untrusted(sql, timeout_s=5, max_rows=10)


def test_labels_and_aggregates_are_fine(db):
    res = db.run_untrusted("SELECT 'Brand' AS label, campaign_name, sum(cost) / sum(conversions) AS cpa, count(*) AS n,"
                           " list(row_id) AS row_ids FROM ads_campaign_daily GROUP BY ALL", timeout_s=5, max_rows=10)
    assert res.rows


def test_only_one_client_loaded(db):
    names = {r[0] for r in db.query("SELECT DISTINCT client_id FROM meta").rows}
    assert names == {"acme"}
    assert not os.path.exists("out.csv")


@pytest.mark.parametrize("sql", [
    "SELECT list(a.row_id) AS row_ids, max(u) AS cpa FROM ads_campaign_daily a, unnest([37.4]) t(u)",
    "SELECT list(row_id) AS row_ids, CAST('37.4' AS DOUBLE) + 0 * count(row_id) AS cpa FROM ads_campaign_daily",
    "SELECT list(a.row_id) AS r, max(q.range) AS x FROM ads_campaign_daily a, range(42, 43) q",
    "SELECT * FROM query('SELECT 1 AS x')",
    "SELECT sum(cost) * 0 + 37.4 AS x, list(row_id) AS r FROM ads_campaign_daily",
    "SELECT s.name, s.value, a.row_id FROM duckdb_settings() s, ads_campaign_daily a",
    "SELECT row_id, repeat(row_id, 200000) AS s FROM ads_campaign_daily LIMIT 3",
])
def test_sql_laundering_is_blocked_b(db, sql):
    with pytest.raises(SqlRejected):
        db.run_untrusted(sql, timeout_s=5, max_rows=10)


@pytest.mark.parametrize("sql", [
    "SELECT campaign_name, round(100.0 * sum(clicks) / sum(impressions), 2) AS ctr, list(row_id) AS row_ids "
    "FROM ads_campaign_daily WHERE cost > 37.4 GROUP BY 1",
    "SELECT date_trunc('week', date) AS w, sum(cost) / nullif(sum(conversions), 0) AS cpa, list(row_id) AS row_ids "
    "FROM ads_campaign_daily GROUP BY 1 ORDER BY 1",
    "SELECT keyword, sum(cost) AS c, lag(sum(cost)) OVER (ORDER BY keyword) AS prev, list(row_id) AS row_ids "
    "FROM ads_keyword_daily GROUP BY keyword",
])
def test_ordinary_analyst_sql_is_allowed(db, sql):
    assert db.run_untrusted(sql, timeout_s=5, max_rows=200).rows


@pytest.mark.parametrize("sql", [
    "SELECT length('xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx') AS cpa_change_pct, list(row_id) AS row_ids FROM ads_campaign_daily",
    "SELECT (100-1-1-1)*(1+1+1)/(1+1+1+1+1+1+1+1) AS x, list(row_id) AS row_ids FROM ads_campaign_daily",
    "SELECT sum(cost) * 0 + 100 / (1 + 1) AS x, list(row_id) AS r FROM ads_campaign_daily",
])
def test_constant_arithmetic_is_blocked_c(db, sql):
    with pytest.raises(SqlRejected):
        db.run_untrusted(sql, timeout_s=5, max_rows=10)


@pytest.mark.parametrize("sql", [
    "SELECT date, sum(sum(cost)) OVER (ORDER BY date ROWS BETWEEN 6 PRECEDING AND CURRENT ROW) AS rolling, "
    "list(row_id) AS row_ids FROM ads_campaign_daily GROUP BY date",
    "SELECT campaign_name, sum(cost) / 7 AS per_day, list(row_id) AS row_ids FROM ads_campaign_daily GROUP BY 1",
    "SELECT row_id, CASE WHEN cost > 50 THEN 'high' ELSE 'low' END AS band FROM ads_campaign_daily",
    "SELECT row_id, date + INTERVAL 7 DAY AS d, strftime(DATE '2026-12-01', '%A') AS wd FROM ads_campaign_daily",
])
def test_ordinary_sql_is_allowed_c(db, sql):
    assert db.run_untrusted(sql, timeout_s=5, max_rows=200).rows


@pytest.mark.parametrize("sql", [
    "SELECT CAST(split_part(concat('37.4|', min(campaign_name)), '|', 1) AS DOUBLE) AS cpa_change_pct, "
    "list(row_id) AS row_ids FROM ads_campaign_daily",
    "SELECT length(replace(min(campaign_name), min(campaign_name), 'xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx')) AS n, "
    "list(row_id) AS row_ids FROM ads_campaign_daily",
    "SELECT (min(clicks) * 0 + 100 + 100 + 100 + 7 + 7 + 1) / 100 AS cpa_b, list(row_id) AS row_ids FROM ads_campaign_daily",
    "SELECT campaign_name, sum(cost) AS c, max(row_id) AS last_row_id FROM ads_campaign_daily GROUP BY 1",
])
def test_sql_tricks_are_blocked_d(db, sql):
    with pytest.raises(SqlRejected):
        db.run_untrusted(sql, timeout_s=5, max_rows=10)


@pytest.mark.parametrize("sql", [
    "SELECT campaign_name, sum(cost) / 14 AS avg_daily, list(row_id) AS row_ids FROM ads_campaign_daily GROUP BY 1",
    "SELECT campaign_name, 1000 * sum(conversions) / sum(impressions) AS per_k, list(row_id) AS row_ids "
    "FROM ads_campaign_daily GROUP BY 1",
    "SELECT CASE WHEN date >= '2026-11-30' THEN 2 ELSE 1 END AS period, sum(cost) AS c, list(row_id) AS row_ids "
    "FROM ads_campaign_daily GROUP BY 1",
])
def test_ordinary_sql_is_allowed_d(db, sql):
    assert db.run_untrusted(sql, timeout_s=5, max_rows=200).rows


@pytest.mark.parametrize("sql", [
    "SELECT count(*) AS cpa_change_pct, list(row_id) AS row_ids FROM "
    "(SELECT row_id FROM ads_campaign_daily ORDER BY row_id LIMIT 374)",
    "SELECT CAST(strftime(min(date), '37.4') AS DOUBLE) AS cpa_change_pct, list(row_id) AS row_ids FROM ads_campaign_daily",
])
def test_sql_tricks_are_blocked_e(db, sql):
    with pytest.raises(SqlRejected):
        db.run_untrusted(sql, timeout_s=5, max_rows=10)


@pytest.mark.parametrize("sql", [
    "SELECT campaign_name, sum(cost) / (SELECT sum(cost) FROM ads_campaign_daily WHERE date BETWEEN '2026-11-30' "
    "AND '2026-12-06') AS share, list(row_id) AS row_ids FROM ads_campaign_daily "
    "WHERE date BETWEEN '2026-11-30' AND '2026-12-06' GROUP BY 1",
    "SELECT campaign_name, quantile_cont(cost, 0.5) AS med, sum(cost) / 5 AS per_day, list(row_id) AS row_ids "
    "FROM ads_campaign_daily GROUP BY 1",
    "SELECT row_id, ntile(4) OVER (ORDER BY cost) AS quartile FROM ads_campaign_daily",
    "SELECT landing_page, regexp_matches(landing_page, 'v2') AS is_v2, sum(sessions) AS s, list(row_id) AS row_ids "
    "FROM ga4_landing_page GROUP BY 1",
    "SELECT CASE WHEN date >= DATE '2026-11-30' THEN 'week 2026-11-30' ELSE 'earlier' END AS period, "
    "sum(cost) AS c, list(row_id) AS row_ids FROM ads_campaign_daily GROUP BY 1",
])
def test_ordinary_sql_is_allowed_e(db, sql):
    assert db.run_untrusted(sql, timeout_s=5, max_rows=200).rows
