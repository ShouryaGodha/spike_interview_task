"""Shared fixtures. Tests never call a real LLM: models are scripted with FunctionModel."""

from __future__ import annotations

import json
import re
import shutil
from pathlib import Path
from typing import Any, Callable

import pytest
from pydantic_ai import models

from app.config import Settings
from app.data.sandbox import ClientDBRegistry
from app.data.source import FixtureDataSource
from app.evidence import Ledger
from app.tools.context import ToolContext

models.ALLOW_MODEL_REQUESTS = False  # any accidental real model call fails the test

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "fixtures"
CANARY = "INITECH-CANARY"


@pytest.fixture
def settings(tmp_path: Path) -> Settings:
    return Settings(
        fixtures_dir=FIXTURES, db_path=tmp_path / "app.db", drafts_dir=tmp_path / "drafts",
        audit_log=tmp_path / "audit.log", llm_api_key="test", web_search_enabled=False,
        _env_file=None,
    )


@pytest.fixture(scope="session")
def registry() -> ClientDBRegistry:
    return ClientDBRegistry(FixtureDataSource(FIXTURES))


@pytest.fixture
def make_ctx(registry: ClientDBRegistry, settings: Settings) -> Callable[[str], ToolContext]:
    def _make(client_id: str, session_id: str = "s-test") -> ToolContext:
        return ToolContext(session_id, client_id, registry, Ledger(session_id), settings)

    return _make


def raw_rows(client: str, table: str, root: Path = FIXTURES) -> list[dict[str, Any]]:
    from decimal import Decimal

    return json.loads((root / client / f"{table}.json").read_text(), parse_float=Decimal)["rows"]


def fact_ids(text: str) -> list[str]:
    return re.findall(r"\[(F\d+)\]", text)


@pytest.fixture
def alt_fixtures(tmp_path: Path) -> Path:
    """A copy of the fixtures with different client IDs ('zeta' from acme, 'omega' from initech)."""
    root = tmp_path / "alt_fixtures"
    for src, dst in (("acme", "zeta"), ("initech", "omega")):
        shutil.copytree(FIXTURES / src, root / dst)
        for f in (root / dst).glob("*.json"):
            f.write_text(f.read_text().replace(f'"client_id": "{src}"', f'"client_id": "{dst}"'))
    return root
