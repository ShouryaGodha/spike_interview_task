"""Public web search for outside context (platform outages, competitor promotions, seasonality news).

Results are stored as W# evidence, rendered in a separate "Public context" section, and never mixed with
the client's own figures. Queries that contain the client's identifiers are refused in code so client
data does not leave the system.
"""

from __future__ import annotations

import re
from typing import Any

from app.tools.context import ToolContext


def _client_identifiers(ctx: ToolContext) -> list[str]:
    meta = ctx.meta
    name = str(meta.get("client_name") or "")
    ids = [ctx.client_id, name, name.split(" ")[0], str(meta.get("google_ads_customer_id") or ""),
           str(meta.get("ga4_property") or "")]
    return [i for i in ids if len(i) >= 3]


def search_public_context(ctx: ToolContext, query: str) -> dict[str, Any]:
    params = {"query": query}
    if not ctx.settings.web_search_enabled:
        return {"status": "DISABLED", "message": "Web search is disabled in this deployment."}
    for ident in _client_identifiers(ctx):
        if re.search(re.escape(ident), query, re.IGNORECASE):
            return {"status": "REFUSED", "message": "Search queries must not contain the client's name or IDs. "
                                                     "Search for public topics only (e.g. 'Google Ads outage December 2026')."}
    try:
        from ddgs import DDGS

        results: list[dict[str, Any]] = []
        for backend in ("auto", "google", "duckduckgo"):  # individual engines are flaky; try a few
            try:
                results = DDGS(timeout=10).text(query, max_results=ctx.settings.web_search_max_results,
                                                backend=backend) or []
            except Exception:
                results = []
            if results:
                break
    except Exception as exc:  # network errors, rate limits: degrade gracefully
        ev = ctx.ledger.new_evidence("search_public_context", params, kind="web",
                                     notes=[f"search failed: {type(exc).__name__}"])
        return {"status": "UNAVAILABLE", "evidence_id": ev.id,
                "message": "Web search failed; say that public context could not be checked."}
    items = [{"title": r.get("title", ""), "url": r.get("href", ""), "snippet": (r.get("body") or "")[:300]}
             for r in results]
    ev = ctx.ledger.new_evidence(
        "search_public_context", params, kind="web", filters="public web search (DuckDuckGo); not client data",
        source_ids={"url": [i["url"] for i in items]}, row_count=len(items),
        strings=[s for i in items for s in (i["title"], i["snippet"])],
        notes=[f"{i['title']} — {i['url']}" for i in items],
    )
    return {"evidence_id": ev.id, "kind": "public web (not client data)", "results": items,
            "instruction": "Use only in public_context, cite this W id, and say whether it is relevant."}
