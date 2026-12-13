"""The Pydantic AI agent: tools, instructions and the verification step (output validator)."""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from datetime import date
from typing import Any, Callable, Literal

from pydantic_ai import Agent, ModelRetry, RunContext
from pydantic_ai.agent.abstract import AgentRetries

from app.answer import Answer
from app.prompts import STATIC_INSTRUCTIONS, client_context
from app.tools import ads, analysis, ga4, web
from app.tools.context import ToolContext, ToolInputError
from app.verify import verify_answer

log = logging.getLogger("agent")

AdsMetric = Literal["cost_per_conversion", "cpc", "conversion_rate", "ctr", "roas", "cost", "conversions",
                    "clicks", "impressions", "conversions_value"]
DecomposeMetric = Literal["cost_per_conversion", "cpc", "conversion_rate", "ctr", "roas", "cost", "conversions",
                          "clicks", "impressions", "conversions_value", "ga4_conversion_rate", "sessions",
                          "key_event_conversions", "purchase_revenue"]
TrafficClass = Literal["google_ads_paid", "other_paid", "non_paid", "unclassified"]


@dataclass
class TurnDeps:
    tool_ctx: ToolContext
    evidence_before: set[str]
    emit: Callable[[dict[str, Any]], None] | None = None
    verification: list[dict[str, Any]] = field(default_factory=list)

    def turn_evidence_ids(self) -> set[str]:
        return set(self.tool_ctx.ledger.evidence) - self.evidence_before


def _call(ctx: RunContext[TurnDeps], fn: Callable[..., dict[str, Any]], **kwargs: Any) -> dict[str, Any]:
    try:
        return fn(ctx.deps.tool_ctx, **kwargs)
    except ToolInputError as exc:
        return {"status": "INVALID_INPUT", "error": str(exc)}
    except Exception as exc:  # never leak internals; report a clean failure the model can reason about
        log.exception("tool %s failed", getattr(fn, "__name__", fn))
        return {"status": "TOOL_ERROR", "error": f"{type(exc).__name__}: tool failed; try different arguments."}


def build_agent() -> Agent[TurnDeps, Answer]:
    agent: Agent[TurnDeps, Answer] = Agent(
        output_type=Answer,
        deps_type=TurnDeps,
        instructions=STATIC_INSTRUCTIONS,
        retries=AgentRetries(tools=2, output=2),
        name="marketing_investigator",
    )

    @agent.instructions
    def _client(ctx: RunContext[TurnDeps]) -> str:
        t = ctx.deps.tool_ctx
        return client_context(t.meta, date.fromisoformat(str(t.meta["data_end"])[:10]))

    # ---- Google Ads ---------------------------------------------------------------------------
    @agent.tool
    def ads_campaign_metrics(
        ctx: RunContext[TurnDeps], client_id: str, start_date: str | None = None, end_date: str | None = None,
        compare_start_date: str | None = None, compare_end_date: str | None = None,
        group_by: Literal["campaign", "device", "campaign_type", "campaign_device", "day", "campaign_day",
                          "total"] = "campaign",
        campaign_type: str | None = None, campaign_names: list[str] | None = None,
        devices: list[str] | None = None, metrics: list[str] | None = None,
    ) -> dict[str, Any]:
        """Google Ads campaign metrics for period B vs comparison period A: spend, clicks, impressions,
        conversions, cost per conversion, CPC, conversion rate (and impression share for Search).

        Args:
            client_id: Client to query; must be this session's client.
            start_date: Start of period B (YYYY-MM-DD). Default: last week.
            end_date: End of period B (YYYY-MM-DD).
            compare_start_date: Start of period A. Default: the equal-length period before B.
            compare_end_date: End of period A.
            group_by: Breakdown dimension.
            campaign_type: Filter, e.g. SEARCH, SHOPPING, DISPLAY.
            campaign_names: Filter to these exact campaign names.
            devices: Filter, e.g. MOBILE, DESKTOP.
            metrics: Subset of: impressions, clicks, cost, conversions, conversions_value, cost_per_conversion,
                cpc, conversion_rate, ctr, roas, search_impression_share, search_budget_lost_impression_share,
                search_rank_lost_impression_share.
        """
        return _call(ctx, ads.ads_campaign_metrics, client_id=client_id, start_date=start_date, end_date=end_date,
                     compare_start_date=compare_start_date, compare_end_date=compare_end_date, group_by=group_by,
                     campaign_type=campaign_type, campaign_names=campaign_names, devices=devices, metrics=metrics)

    @agent.tool
    def ads_keyword_metrics(
        ctx: RunContext[TurnDeps], client_id: str, start_date: str | None = None, end_date: str | None = None,
        compare_start_date: str | None = None, compare_end_date: str | None = None,
        group_by: Literal["keyword", "keyword_device", "ad_group"] = "keyword",
        campaign_names: list[str] | None = None, devices: list[str] | None = None,
        metrics: list[str] | None = None, top_n: int = 12,
    ) -> dict[str, Any]:
        """Google Ads keyword metrics (Search campaigns only) for period B vs A, the top movers by cost change.

        Args:
            client_id: Client to query; must be this session's client.
            start_date: Start of period B (YYYY-MM-DD). Default: last week.
            end_date: End of period B.
            compare_start_date: Start of period A. Default: the equal-length period before B.
            compare_end_date: End of period A.
            group_by: keyword, keyword_device or ad_group.
            campaign_names: Filter to these exact campaign names.
            devices: Filter, e.g. MOBILE, DESKTOP.
            metrics: Same choices as ads_campaign_metrics (no impression share).
            top_n: Number of groups to return, largest absolute cost change first.
        """
        return _call(ctx, ads.ads_keyword_metrics, client_id=client_id, start_date=start_date, end_date=end_date,
                     compare_start_date=compare_start_date, compare_end_date=compare_end_date, group_by=group_by,
                     campaign_names=campaign_names, devices=devices, metrics=metrics, top_n=top_n)

    @agent.tool
    def ads_change_history(
        ctx: RunContext[TurnDeps], client_id: str, start_date: str | None = None, end_date: str | None = None,
        category: Literal["bidding", "budget", "keyword", "ad", "landing_page", "tracking", "status",
                          "uncategorised"] | None = None,
        resource_name_contains: str | None = None,
    ) -> dict[str, Any]:
        """Google Ads change history (bid, budget, bidding strategy, keyword, ad, URL and conversion-tracking
        edits) with event IDs, UTC and local timestamps, weekday, category and affected campaign.
        When nothing matches, returns the nearest events so false premises can be answered.

        Args:
            client_id: Client to query; must be this session's client.
            start_date: First local date (YYYY-MM-DD). Default: start of data.
            end_date: Last local date. Default: end of data.
            category: Filter by category.
            resource_name_contains: Filter by text in the resource (campaign/ad) name.
        """
        return _call(ctx, ads.ads_change_history, client_id=client_id, start_date=start_date, end_date=end_date,
                     category=category, resource_name_contains=resource_name_contains)

    # ---- GA4 ----------------------------------------------------------------------------------
    @agent.tool
    def ga4_source_medium_metrics(
        ctx: RunContext[TurnDeps], client_id: str, start_date: str | None = None, end_date: str | None = None,
        compare_start_date: str | None = None, compare_end_date: str | None = None,
        group_by: Literal["source_medium", "traffic_class", "channel", "day", "total"] = "source_medium",
        traffic_classes: list[TrafficClass] | None = None, source_mediums: list[str] | None = None,
        metrics: list[str] | None = None,
    ) -> dict[str, Any]:
        """GA4 sessions, key-event conversions, conversion rate and revenue by source / medium for B vs A.
        Each row is classified as google_ads_paid, other_paid, non_paid or unclassified; group_by channel
        splits non-paid into organic_search, direct, email, referral and other_non_paid.

        Args:
            client_id: Client to query; must be this session's client.
            start_date: Start of period B (YYYY-MM-DD). Default: last week.
            end_date: End of period B.
            compare_start_date: Start of period A. Default: the equal-length period before B.
            compare_end_date: End of period A.
            group_by: Breakdown dimension.
            traffic_classes: Filter by traffic class (use google_ads_paid to compare with Google Ads).
            source_mediums: Filter by 'source / medium', e.g. 'google / cpc'.
            metrics: Subset of sessions, total_users, engaged_sessions, key_event_conversions, purchase_revenue,
                conversion_rate, revenue_per_session.
        """
        return _call(ctx, ga4.ga4_source_medium_metrics, client_id=client_id, start_date=start_date,
                     end_date=end_date, compare_start_date=compare_start_date, compare_end_date=compare_end_date,
                     group_by=group_by, traffic_classes=traffic_classes, source_mediums=source_mediums,
                     metrics=metrics)

    @agent.tool
    def ga4_landing_page_metrics(
        ctx: RunContext[TurnDeps], client_id: str, start_date: str | None = None, end_date: str | None = None,
        compare_start_date: str | None = None, compare_end_date: str | None = None,
        group_by: Literal["landing_page", "source_medium_landing_page", "traffic_class_landing_page", "day",
                          "total"] = "landing_page",
        traffic_classes: list[TrafficClass] | None = None, source_mediums: list[str] | None = None,
        landing_pages: list[str] | None = None, metrics: list[str] | None = None,
    ) -> dict[str, Any]:
        """GA4 sessions, key-event conversions, conversion rate and revenue by landing page for B vs A.

        Args:
            client_id: Client to query; must be this session's client.
            start_date: Start of period B (YYYY-MM-DD). Default: last week.
            end_date: End of period B.
            compare_start_date: Start of period A. Default: the equal-length period before B.
            compare_end_date: End of period A.
            group_by: Breakdown dimension.
            traffic_classes: Filter by traffic class (google_ads_paid for Google Ads traffic).
            source_mediums: Filter by 'source / medium'.
            landing_pages: Filter to these landing pages.
            metrics: Same choices as ga4_source_medium_metrics.
        """
        return _call(ctx, ga4.ga4_landing_page_metrics, client_id=client_id, start_date=start_date,
                     end_date=end_date, compare_start_date=compare_start_date, compare_end_date=compare_end_date,
                     group_by=group_by, traffic_classes=traffic_classes, source_mediums=source_mediums,
                     landing_pages=landing_pages, metrics=metrics)

    # ---- analysis -----------------------------------------------------------------------------
    @agent.tool
    def investigate_metric_change(
        ctx: RunContext[TurnDeps], client_id: str, metric: AdsMetric = "cost_per_conversion",
        campaign_type: str | None = "SEARCH", start_date: str | None = None, end_date: str | None = None,
        compare_start_date: str | None = None, compare_end_date: str | None = None,
    ) -> dict[str, Any]:
        """Standard investigation of a Google Ads metric change in ONE call: campaign metrics, exact
        contribution decomposition by campaign (with CPC / conversion-rate / volume split), device and keyword,
        weekly trend and noise floor, change history, before/after impact of each relevant change vs a control,
        Ads vs GA4 cross-check (paid only) and GA4 paid landing pages. Returns mandatory data-quality flags.

        Args:
            client_id: Client to query; must be this session's client.
            metric: Metric to explain.
            campaign_type: Campaign type scope, e.g. SEARCH; null for all campaigns.
            start_date: Start of period B (YYYY-MM-DD). Default: last week.
            end_date: End of period B.
            compare_start_date: Start of period A. Default: the week before.
            compare_end_date: End of period A.
        """
        return _call(ctx, analysis.investigate_metric_change, client_id=client_id, metric=metric,
                     campaign_type=campaign_type, start_date=start_date, end_date=end_date,
                     compare_start_date=compare_start_date, compare_end_date=compare_end_date)

    @agent.tool
    def decompose_metric_change(
        ctx: RunContext[TurnDeps], client_id: str, metric: DecomposeMetric = "cost_per_conversion",
        segment_by: Literal["campaign", "device", "campaign_device", "campaign_type", "keyword", "source_medium",
                            "traffic_class", "channel", "landing_page"] = "campaign",
        campaign_type: str | None = "SEARCH", campaign_names: list[str] | None = None,
        traffic_classes: list[TrafficClass] | None = None, start_date: str | None = None,
        end_date: str | None = None, compare_start_date: str | None = None, compare_end_date: str | None = None,
    ) -> dict[str, Any]:
        """Exact decomposition of a metric's change into per-segment contributions that add up to the total
        change (rounding remainder shown). Ads metrics segment by campaign/device/keyword; GA4 metrics
        (ga4_conversion_rate, sessions, key_event_conversions, purchase_revenue) by source_medium,
        traffic_class or landing_page.

        Args:
            client_id: Client to query; must be this session's client.
            metric: Metric to decompose.
            segment_by: Segment dimension.
            campaign_type: Ads campaign type scope (ignored for keyword and GA4 segments).
            campaign_names: Restrict Ads data to these campaigns.
            traffic_classes: Restrict GA4 data to these traffic classes.
            start_date: Start of period B (YYYY-MM-DD). Default: last week.
            end_date: End of period B.
            compare_start_date: Start of period A. Default: the equal-length period before B.
            compare_end_date: End of period A.
        """
        return _call(ctx, analysis.decompose_metric_change, client_id=client_id, metric=metric,
                     segment_by=segment_by, campaign_type=campaign_type, campaign_names=campaign_names,
                     traffic_classes=traffic_classes, start_date=start_date, end_date=end_date,
                     compare_start_date=compare_start_date, compare_end_date=compare_end_date)

    @agent.tool
    def change_event_impact(
        ctx: RunContext[TurnDeps], client_id: str, change_event_id: str, window_days: int = 7,
    ) -> dict[str, Any]:
        """Before/after comparison around one change event: the changed campaign vs other campaigns of the
        same type (control), event day excluded, with overlapping changes listed as confounders.

        Args:
            client_id: Client to query; must be this session's client.
            change_event_id: ID from ads_change_history.
            window_days: Days before and after the event to compare (2-14).
        """
        return _call(ctx, analysis.change_event_impact, client_id=client_id, change_event_id=change_event_id,
                     window_days=window_days)

    @agent.tool
    def weekly_trend(
        ctx: RunContext[TurnDeps], client_id: str, metric: AdsMetric = "cost_per_conversion",
        campaign_type: str | None = "SEARCH", campaign_names: list[str] | None = None,
    ) -> dict[str, Any]:
        """A Google Ads metric for every complete Monday-Sunday week, with the range of earlier weeks
        (noise floor) to judge whether the latest change is unusual.

        Args:
            client_id: Client to query; must be this session's client.
            metric: Metric to trend.
            campaign_type: Campaign type scope; null for all.
            campaign_names: Restrict to these campaigns.
        """
        return _call(ctx, analysis.weekly_trend, client_id=client_id, metric=metric, campaign_type=campaign_type,
                     campaign_names=campaign_names)

    @agent.tool
    def ads_ga4_crosscheck(
        ctx: RunContext[TurnDeps], client_id: str, start_date: str | None = None, end_date: str | None = None,
        compare_start_date: str | None = None, compare_end_date: str | None = None,
    ) -> dict[str, Any]:
        """Google Ads conversions vs GA4 key events, with GA4 split into google_ads_paid, other_paid and
        non_paid (and non-paid by channel: organic search, direct, email, referral), period totals and a daily
        series. Flags when they move differently and which non-paid channel drives any non-paid change.

        Args:
            client_id: Client to query; must be this session's client.
            start_date: Start of period B (YYYY-MM-DD). Default: last week.
            end_date: End of period B.
            compare_start_date: Start of period A. Default: the equal-length period before B.
            compare_end_date: End of period A.
        """
        return _call(ctx, analysis.ads_ga4_crosscheck, client_id=client_id, start_date=start_date,
                     end_date=end_date, compare_start_date=compare_start_date, compare_end_date=compare_end_date)

    @agent.tool
    def attribute_causes(
        ctx: RunContext[TurnDeps], client_id: str, decomposition_evidence_id: str, change_event_ids: list[str],
    ) -> dict[str, Any]:
        """Contributions BY CAUSE that add up to the total change. Give the change events you consider
        candidate causes (supported or cannot be determined); code assigns each one the parts of its
        campaign's contribution that this kind of change acts through (bidding: click volume, CPC and
        conversion rate; budget or keyword: click volume; landing page, ad, tracking: conversion rate).
        Overlapping claims are shown as shared, the rest as 'not explained', and every row is also estimated a
        second way (a tracking change: from the Ads vs GA4 gap; others: undoing only that change). Call it before labelling any cause supported; cite its handles in `contribution`.

        Args:
            client_id: Client to query; must be this session's client.
            decomposition_evidence_id: E# of the by-campaign decompose_metric_change result.
            change_event_ids: Change events to attribute, e.g. ["acme-chg-0010", "acme-chg-0011"].
        """
        return _call(ctx, analysis.attribute_causes, client_id=client_id,
                     decomposition_evidence_id=decomposition_evidence_id, change_event_ids=change_event_ids)

    @agent.tool
    def run_sql(ctx: RunContext[TurnDeps], client_id: str, sql: str, purpose: str) -> dict[str, Any]:
        """Run one read-only SELECT (DuckDB SQL) in a sandbox that contains ONLY this session's client data,
        for questions the other tools cannot answer. Tables: ads_campaign_daily, ads_keyword_daily,
        ads_change_history, ga4_source_medium, ga4_landing_page, meta. The result must include lineage:
        row_id (or list(row_id) AS row_ids for aggregates; change_event_id for change history). Values
        must be computed from the tables: numbers typed into the query are rejected.
        Ratios of DECIMAL columns return DOUBLE; that is fine.

        Args:
            client_id: Client to query; must be this session's client.
            sql: A single SELECT statement.
            purpose: One line on what the query computes (shown to reviewers).
        """
        return _call(ctx, sql.run_sql, client_id=client_id, sql=sql, purpose=purpose)

    @agent.tool
    def search_public_context(ctx: RunContext[TurnDeps], query: str) -> dict[str, Any]:
        """Search the public web for outside context (platform outages, holidays, competitor promotions).
        Never include the client's name or IDs. Results are not client data.

        Args:
            query: Public search query.
        """
        return _call(ctx, web.search_public_context, query=query)

    @agent.output_validator
    def verify(ctx: RunContext[TurnDeps], output: Answer) -> Answer:
        ledger = ctx.deps.tool_ctx.ledger
        meta = ctx.deps.tool_ctx.meta
        ids = {str(meta.get(k) or "") for k in ("client_id", "client_name", "google_ads_customer_id", "ga4_property")}
        report = verify_answer(output, ledger, ctx.deps.turn_evidence_ids(), extra_phrases=ids)
        record = {"attempt": len(ctx.deps.verification) + 1, "ok": report.ok, "problems": report.problems,
                  "facts_checked": len(report.facts_used), "citations_checked": len(report.evidence_cited)}
        ctx.deps.verification.append(record)
        if ctx.deps.emit:
            ctx.deps.emit({"type": "verification", **record})
        if not report.ok:
            raise ModelRetry(
                "Verification failed. Fix these problems and return the full corrected answer:\n- "
                + "\n- ".join(report.problems[:15])
            )
        return output

    return agent

