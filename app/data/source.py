"""The only module that reads client data files.

Swap `FixtureDataSource` for an API-backed implementation of `DataSource` to use live Google Ads / GA4
data; nothing else in the app touches the files.
"""

from __future__ import annotations

import json
import re
from decimal import Decimal
from pathlib import Path
from typing import Any, Protocol

TABLES = (
    "ads_campaign_daily",
    "ads_keyword_daily",
    "ads_change_history",
    "ga4_source_medium",
    "ga4_landing_page",
)

_CLIENT_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_\-]{0,63}$")


class UnknownClient(Exception):
    """Raised when a client ID does not name a data directory. Never lists the valid IDs."""


class DataIntegrityError(Exception):
    """Raised when a file's contents disagree with the directory it was loaded from."""


class DataSource(Protocol):
    def list_clients(self) -> list[str]: ...

    def load_meta(self, client_id: str) -> dict[str, Any]: ...

    def load_rows(self, client_id: str, table: str) -> list[dict[str, Any]]: ...


class FixtureDataSource:
    """Reads `<root>/<client_id>/<table>.json` files (the layout described in fixtures/README.md)."""

    def __init__(self, root: Path) -> None:
        self.root = Path(root).resolve()
        if not self.root.is_dir():
            raise FileNotFoundError(f"FIXTURES_DIR does not exist: {self.root}")

    def list_clients(self) -> list[str]:
        return sorted(
            p.name
            for p in self.root.iterdir()
            if p.is_dir() and (p / "meta.json").is_file() and _CLIENT_ID_RE.match(p.name)
        )

    def _client_dir(self, client_id: str) -> Path:
        # Exact, case-sensitive membership in the directory listing. This rejects path traversal
        # ("../x"), absolute paths and case variants (macOS file systems are case-insensitive).
        if not isinstance(client_id, str) or client_id not in self.list_clients():
            raise UnknownClient("unknown client")
        path = (self.root / client_id).resolve()
        if path.parent != self.root:
            raise UnknownClient("unknown client")
        return path

    def _read(self, path: Path) -> Any:
        with path.open("r", encoding="utf-8") as fh:
            # Decimal keeps money and conversion values exact.
            return json.load(fh, parse_float=Decimal)

    def load_meta(self, client_id: str) -> dict[str, Any]:
        meta = self._read(self._client_dir(client_id) / "meta.json")
        if meta.get("client_id") != client_id:
            raise DataIntegrityError(f"meta.json client_id does not match directory {client_id!r}")
        return meta

    def load_rows(self, client_id: str, table: str) -> list[dict[str, Any]]:
        if table not in TABLES:
            raise ValueError(f"unknown table {table!r}")
        doc = self._read(self._client_dir(client_id) / f"{table}.json")
        if isinstance(doc, dict):
            if doc.get("client_id") not in (None, client_id):
                raise DataIntegrityError(f"{table}.json client_id does not match directory {client_id!r}")
            rows = doc.get("rows", [])
        else:
            rows = doc
        if not isinstance(rows, list):
            raise DataIntegrityError(f"{table}.json has no row list")
        return rows
