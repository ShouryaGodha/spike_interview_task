"""Per-client, locked-down DuckDB database.

Each client gets its own in-memory database that holds *only* that client's rows. After loading, the
connection is locked so SQL cannot read files, reach the network, load extensions, scan Python
variables or change settings. Agent-written SQL runs here, so even a malicious query can only see the
session's own client.
"""

from __future__ import annotations

import json
import re
import threading
from dataclasses import dataclass
from datetime import date, datetime, timezone
from decimal import Decimal
from typing import Any

import duckdb

from app.data.source import TABLES, DataSource

D = "DECIMAL(18,6)"

SCHEMA: dict[str, list[tuple[str, str]]] = {
    "ads_campaign_daily": [
        ("row_id", "VARCHAR"), ("date", "DATE"), ("campaign_id", "BIGINT"), ("campaign_name", "VARCHAR"),
        ("campaign_type", "VARCHAR"), ("device", "VARCHAR"), ("impressions", "BIGINT"), ("clicks", "BIGINT"),
        ("cost", D), ("conversions", D), ("conversions_value", D),
        ("search_impression_share", D), ("search_budget_lost_impression_share", D),
        ("search_rank_lost_impression_share", D),
    ],
    "ads_keyword_daily": [
        ("row_id", "VARCHAR"), ("date", "DATE"), ("campaign_id", "BIGINT"), ("campaign_name", "VARCHAR"),
        ("ad_group", "VARCHAR"), ("keyword", "VARCHAR"), ("match_type", "VARCHAR"), ("device", "VARCHAR"),
        ("impressions", "BIGINT"), ("clicks", "BIGINT"), ("cost", D), ("conversions", D),
        ("conversions_value", D),
    ],
    "ads_change_history": [
        ("change_event_id", "VARCHAR"), ("timestamp_utc", "TIMESTAMP"),  # user_email is never loaded
        ("resource_type", "VARCHAR"), ("resource_name", "VARCHAR"), ("change_type", "VARCHAR"),
        ("old_value", "VARCHAR"), ("new_value", "VARCHAR"),
    ],
    "ga4_source_medium": [
        ("row_id", "VARCHAR"), ("date", "DATE"), ("session_source", "VARCHAR"), ("session_medium", "VARCHAR"),
        ("sessions", "BIGINT"), ("total_users", "BIGINT"), ("engaged_sessions", "BIGINT"),
        ("key_event_conversions", D), ("purchase_revenue", D),
    ],
    "ga4_landing_page": [
        ("row_id", "VARCHAR"), ("date", "DATE"), ("session_source", "VARCHAR"), ("session_medium", "VARCHAR"),
        ("landing_page", "VARCHAR"), ("sessions", "BIGINT"), ("total_users", "BIGINT"),
        ("engaged_sessions", "BIGINT"), ("key_event_conversions", D), ("purchase_revenue", D),
    ],
}
assert set(SCHEMA) == set(TABLES)

META_COLUMNS = [
    ("client_id", "VARCHAR"), ("client_name", "VARCHAR"), ("currency", "VARCHAR"), ("timezone", "VARCHAR"),
    ("google_ads_customer_id", "VARCHAR"), ("ga4_property", "VARCHAR"), ("data_start", "DATE"),
    ("data_end", "DATE"),
]

# Applied in this order after loading. Order matters: external access must be disabled before the
# local file system, and the configuration is locked last so none of it can be undone by SQL.
LOCKDOWN = [
    "SET autoinstall_known_extensions = false",
    "SET autoload_known_extensions = false",
    "SET allow_community_extensions = false",
    "SET python_enable_replacements = false",
    "SET allow_persistent_secrets = false",
    "SET temp_directory = ''",
    "SET max_temp_directory_size = '0B'",
    "SET memory_limit = '512MB'",
    "SET threads = 2",
    "SET enable_external_access = false",
    "SET disabled_filesystems = 'LocalFileSystem'",
    "SET lock_configuration = true",
]


class SqlRejected(Exception):
    """Agent-written SQL that is not a single read-only SELECT, or that failed / timed out."""


# Functions agent SQL may call (aggregates, window functions and common scalars). Anything else, including
# table functions such as unnest, range, query or duckdb_settings, is rejected.
ALLOWED_FUNCTIONS = frozenset("""
sum count count_star avg mean min max list array_agg string_agg median quantile_cont quantile_disc stddev
stddev_samp stddev_pop var_samp var_pop first last any_value arg_max arg_min bool_and bool_or
round trunc abs coalesce nullif greatest least ceil ceiling floor sqrt ln log log10 exp power pow sign
date_trunc date_part datepart extract strftime dayname monthname dayofweek isodow week weekofyear year month day
date_diff datediff date_sub age
lower upper concat length substring substr regexp_matches contains starts_with ends_with replace trim split_part
prefix suffix len array_length list_sort list_distinct to_days to_weeks to_months to_hours
lag lead row_number rank dense_rank percent_rank cume_dist ntile first_value last_value nth_value
""".split())
# Numbers that may be typed into a result column: scaling (x 100) and identities. Anything else in a
# result column would be a figure the data did not produce.
ALLOWED_CONSTANTS = frozenset({str(i) for i in range(32)} | {"52", "100", "365", "1000"}
                              | {f"{i}.0" for i in (0, 1, 7, 14, 100, 1000)})
MAX_CONSTANTS_PER_COLUMN = 3  # "100 + 100 + 100 + 7 + ..." builds a number out of allowed constants
# Parts of an expression that hold settings or conditions, not result values (window frames, CASE tests).
NON_VALUE_KEYS = frozenset({"start_expr", "end_expr", "offset_expr", "when_expr", "filter_expr", "where_clause",
                            "having"})
PATTERN_FUNCTIONS = frozenset({"regexp_matches", "contains", "starts_with", "ends_with", "prefix", "suffix"})
PARAMETER_FUNCTIONS = frozenset({"round", "quantile_cont", "quantile_disc", "ntile", "nth_value", "date_trunc",
                                 "date_part", "datepart", "date_diff", "datediff"})
# Functions that turn constants into labels or intervals, not figures (e.g. strftime(DATE '...', '%A')).
LABEL_FUNCTIONS = frozenset({"strftime", "dayname", "monthname", "to_days", "to_weeks", "to_months", "to_hours"})


def _reads_data(n: Any) -> bool:
    return any(x.get("class") in ("COLUMN_REF", "STAR") or x.get("function_name") == "count_star" for x in _walk(n))


def _walk(node: Any):
    if isinstance(node, dict):
        yield node
        for v in node.values():
            yield from _walk(v)
    elif isinstance(node, list):
        for v in node:
            yield from _walk(v)


def _typed_numbers(expr: Any) -> list[str]:
    """Numeric literals inside a result-column expression, except round()'s precision argument."""
    found: list[str] = []
    counted: list[str] = []

    def visit(n: Any, skip: bool = False) -> None:
        if isinstance(n, list):
            for v in n:
                visit(v, skip)
            return
        if not isinstance(n, dict):
            return
        if n.get("class") == "CONSTANT" and not skip:
            lit = n.get("literal") or {}
            text = str(lit.get("text", "?"))
            if lit.get("kind") == "STRING":
                digits = re.sub(r"\d{4}-\d{2}-\d{2}", "", text)  # a label such as 'week 2026-11-30' is fine
                if re.search(r"\d", digits) or len(text) > 30:  # '37.4|' or a long filler string for length()
                    found.append(repr(text[:12]))
            elif lit.get("kind") not in ("NULL_LITERAL", "BOOLEAN"):
                counted.append(text)
                if text not in ALLOWED_CONSTANTS:
                    found.append(text)
            return
        if n.get("class") == "CAST" and (n.get("child") or {}).get("class") == "CONSTANT":
            found.append(f"CAST({(n['child'].get('literal') or {}).get('text', '?')})")
            return
        if n.get("class") in ("FUNCTION", "WINDOW") and n.get("function_name") not in LABEL_FUNCTIONS \
                and not _reads_data(n) and not skip:
            found.append(f"{n.get('function_name')}(…) of constants")  # constant arithmetic, length('xxx'), …
            return
        name = n.get("function_name")
        args = [a.get("expression") if isinstance(a, dict) and "expression" in a else a
                for a in n.get("children", n.get("arguments", []))] if n.get("class") in ("FUNCTION", "WINDOW") else []
        if name in LABEL_FUNCTIONS or name in PATTERN_FUNCTIONS:
            # date literals, format strings ('%A') and match patterns ('v2') are not values; anything else is
            for a in args:
                if _reads_data(a):
                    visit(a, skip)
                    continue
                for c in _walk(a):  # a constant argument: only a date, a format string or a match pattern
                    lit = c.get("literal") or {} if c.get("class") == "CONSTANT" else {}
                    text = str(lit.get("text", ""))
                    if name in LABEL_FUNCTIONS and lit.get("kind") == "STRING" and "%" not in text \
                            and re.search(r"\d", re.sub(r"\d{4}-\d{2}-\d{2}", "", text)):
                        found.append(repr(text[:12]))
            return
        if name in PARAMETER_FUNCTIONS:  # round(x, 2), quantile_cont(x, 0.5), ntile(4): parameters, not values
            for k, a in enumerate(args):
                visit(a, skip=skip or k > 0 or name == "ntile")
            return
        for k, v in n.items():
            if k not in NON_VALUE_KEYS:
                visit(v, skip)

    visit(expr)
    if len(counted) > MAX_CONSTANTS_PER_COLUMN:
        found.append(f"{len(counted)} numeric constants")
    return found


def check_select_shape(sql: str) -> None:
    """Allow-list check of agent SQL, done with DuckDB's own parser (json_serialize_sql) on a separate empty
    connection, so nothing executes here.

    - It must read at least one table, and only base tables (no table functions or VALUES lists).
    - It may call only ALLOWED_FUNCTIONS.
    - A result column may not contain a typed number (beyond 0, 1, 100 or a round() precision) or a cast of
      a constant. Otherwise the model could "compute" 37.4 with `SELECT 37.4 AS x` and get a citable figure
      that no data produced.
    """
    with duckdb.connect(":memory:") as parser:
        tree = json.loads(parser.execute("SELECT json_serialize_sql(?)", [sql]).fetchone()[0])
    if tree.get("error"):
        raise SqlRejected(f"could not parse SQL: {tree.get('error_message', '')}")
    nodes = list(_walk(tree["statements"]))
    if not any(n.get("type") == "BASE_TABLE" and n.get("table_name") for n in nodes):
        raise SqlRejected("the query must read at least one table")
    top = tree["statements"][0]["node"]
    for sel in (n for n in nodes if n.get("type") == "SELECT_NODE" and n is not top):
        if any(m.get("type") == "LIMIT_MODIFIER" for m in sel.get("modifiers", [])):
            raise SqlRejected("LIMIT is only allowed on the outer query (a limited subquery can mint a count)")
    for n in nodes:
        if n.get("type") in ("TABLE_FUNCTION", "EXPRESSION_LIST"):
            raise SqlRejected("only the client's tables may be read (no table functions or VALUES lists)")
        name = n.get("function_name")
        if name and n.get("class") in ("FUNCTION", "WINDOW") and not n.get("is_operator") \
                and name.lower() not in ALLOWED_FUNCTIONS:
            raise SqlRejected(f"function {name}() is not allowed in agent SQL")
    for sel in (n for n in nodes if n.get("type") == "SELECT_NODE"):
        for expr in sel.get("select_list", []):
            alias = (expr.get("alias") or "").lower()
            if ("row_id" in alias or "change_event_id" in alias) and expr.get("class") == "FUNCTION" \
                    and expr.get("function_name") not in ("list", "array_agg"):
                raise SqlRejected(f"lineage column {alias!r} must be the row IDs themselves (row_id, or "
                                  "list(row_id) for aggregates), not one value such as max(row_id)")
            typed = _typed_numbers(expr)
            if typed:
                raise SqlRejected(
                    f"result column {expr.get('alias') or 'without alias'!r} contains a number typed into the "
                    f"query ({', '.join(typed[:3])}); result values must be computed from the tables")


@dataclass
class QueryResult:
    columns: list[str]
    rows: list[tuple[Any, ...]]
    truncated: bool = False

    def dicts(self) -> list[dict[str, Any]]:
        return [dict(zip(self.columns, r)) for r in self.rows]


def _coerce(value: Any, sql_type: str) -> Any:
    if value is None or value == "":
        return None if sql_type != "VARCHAR" else value
    if sql_type == "TIMESTAMP" and isinstance(value, str):
        dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
        if dt.tzinfo is not None:
            dt = dt.astimezone(timezone.utc).replace(tzinfo=None)
        return dt
    if sql_type == "DATE" and isinstance(value, str):
        return date.fromisoformat(value[:10])
    if sql_type.startswith("DECIMAL") and not isinstance(value, Decimal):
        return Decimal(str(value))
    return value


class ClientDB:
    """One client's data in a locked, in-memory DuckDB database."""

    def __init__(self, source: DataSource, client_id: str) -> None:
        self.client_id = client_id
        self.meta = source.load_meta(client_id)
        self._lock = threading.Lock()
        self._con = duckdb.connect(":memory:")
        for table, cols in SCHEMA.items():
            self._create_and_load(table, cols, source.load_rows(client_id, table))
        self._create_and_load("meta", META_COLUMNS, [self.meta])
        for stmt in LOCKDOWN:
            self._con.execute(stmt)
        self.lineage_ids = self._lineage_ids()
        self.campaigns = self.query(
            "SELECT DISTINCT campaign_id, campaign_name, campaign_type FROM ads_campaign_daily ORDER BY 1"
        ).dicts()
        # Tolerate a meta.json without a data range: derive it from the Ads rows.
        if not self.meta.get("data_start") or not self.meta.get("data_end"):
            lo, hi = self.query("SELECT min(date), max(date) FROM ads_campaign_daily").rows[0]
            self.meta = {**self.meta, "data_start": self.meta.get("data_start") or str(lo),
                         "data_end": self.meta.get("data_end") or str(hi)}

    def _create_and_load(self, table: str, cols: list[tuple[str, str]], rows: list[dict[str, Any]]) -> None:
        col_sql = ", ".join(f'"{name}" {typ}' for name, typ in cols)
        self._con.execute(f'CREATE TABLE "{table}" ({col_sql})')
        if rows:
            placeholders = ", ".join("?" for _ in cols)
            values = [tuple(_coerce(r.get(name), typ) for name, typ in cols) for r in rows]
            self._con.executemany(f'INSERT INTO "{table}" VALUES ({placeholders})', values)

    def _lineage_ids(self) -> frozenset[str]:
        """Every row_id and change_event_id in this client's data, to check lineage returned by model SQL."""
        ids: set[str] = set()
        for table in SCHEMA:
            col = "change_event_id" if table == "ads_change_history" else "row_id"
            ids.update(r[0] for r in self._con.execute(f'SELECT "{col}" FROM "{table}"').fetchall() if r[0])
        return frozenset(ids)

    # ---- trusted SQL (written by us, parameterised) -------------------------------------------
    def query(self, sql: str, params: list[Any] | None = None) -> QueryResult:
        with self._lock:
            cur = self._con.execute(sql, params or [])
            cols = [d[0] for d in cur.description]
            return QueryResult(cols, cur.fetchall())

    # ---- untrusted SQL (written by the model) --------------------------------------------------
    def run_untrusted(self, sql: str, *, timeout_s: float, max_rows: int) -> QueryResult:
        sql = sql.strip().rstrip(";").strip()
        if not sql:
            raise SqlRejected("empty query")
        with self._lock:
            try:
                statements = self._con.extract_statements(sql)
            except duckdb.Error as exc:
                raise SqlRejected(f"could not parse SQL: {exc}") from exc
            if len(statements) != 1:
                raise SqlRejected("exactly one statement is allowed")
            if statements[0].type != duckdb.StatementType.SELECT:
                raise SqlRejected(f"only SELECT is allowed (got {statements[0].type.name})")
            check_select_shape(sql)
            timer = threading.Timer(timeout_s, self._con.interrupt)
            timer.start()
            try:
                cur = self._con.execute(sql)
                cols = [d[0] for d in cur.description]
                rows = cur.fetchmany(max_rows + 1)
            except duckdb.InterruptException as exc:
                raise SqlRejected(f"query exceeded the {timeout_s:g}s time limit") from exc
            except duckdb.Error as exc:
                raise SqlRejected(f"{type(exc).__name__}: {str(exc).splitlines()[0]}") from exc
            finally:
                timer.cancel()
        truncated = len(rows) > max_rows
        return QueryResult(cols, rows[:max_rows], truncated)

    def schema_description(self) -> str:
        lines = []
        for table, cols in SCHEMA.items():
            lines.append(f"{table}({', '.join(f'{n} {t}' for n, t in cols)})")
        lines.append(f"meta({', '.join(f'{n} {t}' for n, t in META_COLUMNS)})")
        return "\n".join(lines)


class ClientDBRegistry:
    """Caches one ClientDB per client ID. Keys are exact client IDs, so nothing is shared."""

    def __init__(self, source: DataSource) -> None:
        self.source = source
        self._dbs: dict[str, ClientDB] = {}
        self._lock = threading.Lock()

    def get(self, client_id: str) -> ClientDB:
        with self._lock:
            db = self._dbs.get(client_id)
            if db is None:
                db = ClientDB(self.source, client_id)
                self._dbs[client_id] = db
            return db
