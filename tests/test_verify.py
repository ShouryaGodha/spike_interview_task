"""The verification step: figures must be tool-produced handles; flags must be acknowledged."""

from __future__ import annotations

import pytest

from app.answer import Answer, Cause, PublicContextItem
from app.render import render_answer
from app.tools import analysis, web
from app.verify import free_numerals, known_ids, known_phrases, verify_answer


@pytest.fixture
def acme(make_ctx):
    ctx = make_ctx("acme")
    out = analysis.investigate_metric_change(ctx, "acme")
    return ctx, out


def handles(out):
    s = out["steps"]["2_decompose_by_campaign"]["summary"]
    return {k: v.split("[")[1].rstrip("]") for k, v in s.items()}, out["steps"]["2_decompose_by_campaign"]["evidence_id"]


def attribution(ctx, out) -> dict:
    e = out["steps"]["2_decompose_by_campaign"]["evidence_id"]
    return analysis.attribute_causes(ctx, "acme", e, ["acme-chg-0010", "acme-chg-0011"])


def good_answer(out, attr=None) -> Answer:
    h, e = handles(out)
    contribution = f"see [{e}]"
    if attr:
        contribution = f"[[{attr['by_cause']['acme-chg-0010']['contribution'].split('[')[1].rstrip(']')}]]"
    return Answer(
        headline=f"Search cost per conversion rose from [[{h['A']}]] to [[{h['B']}]] ([[{h['pct_change']}]]) [{e}].",
        findings=[f"Search - Generic switched to Maximize Clicks on Tuesday 2026-12-01 (acme-chg-0010) [{e}]."],
        causes=[Cause(cause="Bidding strategy change acme-chg-0010", label="supported",
                      contribution=contribution, evidence=f"CPC rose after the change [{e}].", evidence_ids=[e])],
        contribution_tables=[e],
        client_message=f"Cost per conversion rose to [[{h['B']}]] last week.",
    )


def test_good_answer_passes(acme):
    ctx, out = acme
    attr = attribution(ctx, out)
    rep = verify_answer(good_answer(out, attr), ctx.ledger)
    assert rep.ok, rep.problems
    md = render_answer(good_answer(out, attr), ctx.ledger, ctx.meta, turn_evidence_ids=set(ctx.ledger.evidence))
    assert "$12.94" in md and "$17.79" in md and "### Sources" in md and "acme-adscamp-" in md
    assert "by cause" in md and "Not explained by any listed change" in md  # attribution table shown


def test_supported_cause_needs_attribution(acme):
    ctx, out = acme
    problems = " ".join(verify_answer(good_answer(out), ctx.ledger).problems)
    assert "attribute_causes" in problems


def test_typed_figures_are_caught(acme):
    """The 'what it caught' case: a model that does its own arithmetic is rejected."""
    ctx, out = acme
    ans = good_answer(out)
    ans.headline = "Search cost per conversion rose 37% from $12.94 to $17.79."
    rep = verify_answer(ans, ctx.ledger)
    assert not rep.ok
    assert any("'37%'" in p and "'$12.94'" in p for p in rep.problems)


def test_unknown_and_bare_handles_are_caught(acme):
    ctx, out = acme
    ans = good_answer(out)
    ans.findings.append("Generic contributed [[F99999]] and F12 of the change.")
    problems = " ".join(verify_answer(ans, ctx.ledger).problems)
    assert "unknown fact handle [[F99999]]" in problems and "double brackets" in problems


def test_quantitative_words_are_caught(acme):
    ctx, out = acme
    ans = good_answer(out)
    ans.findings.append("Brand budget-lost impression share roughly doubled.")
    assert any("doubled" in p for p in verify_answer(ans, ctx.ledger).problems)


def test_dates_ids_and_verbatim_values_are_allowed(acme):
    ctx, _ = acme
    verbatim = ctx.ledger.verbatim_strings()
    text = ("On Tuesday 2026-12-01 at 09:05 EST (Dec 1, 2026) acme-chg-0010 changed TARGET_CPA (target 30.00) to "
            "MAXIMIZE_CLICKS for seven days; Brand RSA #3 and /pricing-v2 were unchanged over 7 days.")
    assert free_numerals(text, verbatim) == []


def test_cause_needs_evidence(acme):
    ctx, out = acme
    ans = good_answer(out)
    ans.causes.append(Cause(cause="Seasonality", label="supported", evidence="Probably seasonal.", evidence_ids=[]))
    assert any("needs evidence_ids" in p for p in verify_answer(ans, ctx.ledger).problems)


def test_tracking_change_blocks_unsupported_labels(make_ctx):
    ctx = make_ctx("globex")
    out = analysis.investigate_metric_change(ctx, "globex")
    e = out["steps"]["2_decompose_by_campaign"]["evidence_id"]
    ans = Answer(headline=f"CPA rose [{e}].", causes=[Cause(
        cause="Landing page change globex-chg-0009", label="supported", evidence=f"[{e}]", evidence_ids=[e])])
    problems = " ".join(verify_answer(ans, ctx.ledger).problems)
    assert "conversion tracking changed" in problems
    assert "TRACKING_CHANGE_IN_WINDOW" in problems and "ADS_GA4_DIVERGENCE" in problems


def test_web_evidence_kept_separate(make_ctx):
    ctx = make_ctx("acme")
    out = analysis.decompose_metric_change(ctx, "acme")
    w = ctx.ledger.new_evidence("search_public_context", {"query": "x"}, kind="web", strings=["outage"])
    ans = Answer(headline=f"CPA rose [{out['evidence_id']}] [{w.id}].",
                 public_context=[PublicContextItem(summary="s", relevance="r", evidence_ids=[out["evidence_id"]])])
    problems = " ".join(verify_answer(ans, ctx.ledger).problems)
    assert "belongs in public_context" in problems and "cite only W#" in problems


def test_web_search_refuses_client_identifiers(make_ctx, settings):
    settings.web_search_enabled = True
    ctx = make_ctx("acme")
    assert web.search_public_context(ctx, "Acme Outdoor Co google ads outage")["status"] == "REFUSED"
    assert web.search_public_context(ctx, "123-456-7890")["status"] == "REFUSED"


def test_change_values_need_handles_but_phrases_may_be_quoted(acme):
    ctx, _ = acme
    verbatim = ctx.ledger.verbatim_strings()
    # Change values are figures too: they have handles now, so typing them is rejected...
    assert free_numerals("Brand budget cut from 300 to 220 per day ($300 → $220).", verbatim) == [
        "300", "220", "$300", "$220"]
    assert free_numerals("Brand budget fell 27%.", verbatim) == ["27%"]
    assert free_numerals("CPA was 17.79.", verbatim) == ["17.79"]  # metric values only via handles
    # ...but a recorded change value may be quoted whole, as a phrase from the data
    assert free_numerals("Generic moved from TARGET_CPA (target 30.00) to MAXIMIZE_CLICKS.",
                         known_phrases(ctx.ledger)) == []


@pytest.mark.parametrize("text", ["comparing 23-29 Nov vs 30 Nov-6 Dec", "changes on 16 and 18 November",
                                  "globex-chg-0005, -0006 and -0007", "Nov 16, 2026 at 14:05 UTC"])
def test_date_ranges_and_id_fragments_are_not_figures(text):
    assert free_numerals(text, set(), ids={"globex-chg-0005"}) == []


@pytest.mark.parametrize("text,bad", [("CPA rose 37%", "37%"), ("cost was $0.50", "$0.50"), ("ratio 0.79", "0.79"),
                                      ("up 5 pp", "5 pp")])
def test_metric_like_numbers_are_figures(text, bad):
    assert free_numerals(text, set()) == [bad]


def test_list_fields_accept_json_encoded_strings():
    a = Answer(headline="h", findings=['["first paragraph", "second paragraph"]'], gaps_and_assumptions="one gap")
    assert a.findings == ["first paragraph", "second paragraph"] and a.gaps_and_assumptions == ["one gap"]


# ---- bypass attempts: each must be caught ----------------------------------------------
@pytest.mark.parametrize("text", [
    "Search cost per conversion rose roughly forty percent, about a third more than usual.",
    "Conversions fell by three quarters; spend was up a fifth.",
    "Brand lost half of its clicks.",
    "CPC was five times higher.",
])
def test_figures_in_words_are_caught(acme, text):
    ctx, out = acme
    ans = good_answer(out, attribution(ctx, out))
    ans.findings.append(text)
    assert any("written in words" in p for p in verify_answer(ans, ctx.ledger).problems)


def test_small_counts_and_time_halves_are_fine():
    from app.verify import number_words
    assert number_words("Two campaigns changed in the first half of the week; seven days of data.") == []


@pytest.mark.parametrize("text,bad", [("Spend was $2050 last week.", "$2050"), ("conversions hit 1999", "1999")])
def test_year_like_numbers_are_figures(text, bad):
    assert free_numerals(text, set()) == [bad]


def test_years_in_date_context_are_fine():
    assert free_numerals("In 2026, during December 2026, the week of 1 Dec 2026, late 2026-11.", set(),
                         {"2026"}) == []
    # "of 2026" must not swallow the year of an ISO date (a live false positive)
    assert free_numerals("in the week of 2026-11-23 to 2026-11-29", set()) == []


def test_web_numbers_cannot_become_client_figures(make_ctx):
    ctx = make_ctx("acme")
    out = analysis.decompose_metric_change(ctx, "acme")
    ctx.ledger.new_evidence("search_public_context", {"query": "x"}, kind="web",
                            strings=["Industry report: cost per conversion up 41% ... CPC rise 23.5%"])
    ans = Answer(headline=f"Search cost per conversion rose 41% and CPC 23.5% [{out['evidence_id']}].")
    problems = " ".join(verify_answer(ans, ctx.ledger).problems)
    assert "'41%'" in problems and "'23.5%'" in problems
    # ...but a public-context summary may quote its own source
    ans = Answer(headline=f"CPA rose [{out['evidence_id']}].",
                 public_context=[PublicContextItem(summary="A report says CPC rose 23.5%.", relevance="General.",
                                                   evidence_ids=["W1"])])
    assert verify_answer(ans, ctx.ledger).ok


def test_sql_strings_cannot_launder_figures(make_ctx):
    from app.tools import sql
    ctx = make_ctx("acme")
    out = sql.run_sql(ctx, "acme", "SELECT '37.4%' AS note, campaign_name, list(row_id) AS row_ids "
                                   "FROM ads_campaign_daily GROUP BY ALL", "x")
    assert out["status"] == "SQL_REJECTED"  # a typed number in a string column is rejected up front
    out = sql.run_sql(ctx, "acme", "SELECT 'Brand note' AS note, campaign_name, list(row_id) AS row_ids "
                                   "FROM ads_campaign_daily GROUP BY ALL", "x")
    ans = Answer(headline=f"CPA rose 37.4% [{out['evidence_id']}].")  # and SQL text never whitelists a figure
    assert any("'37.4%'" in p for p in verify_answer(ans, ctx.ledger).problems)


def test_identifier_cannot_hide_a_figure():
    known = {"acme-chg-0010", "acme-adscamp-000337"}
    assert free_numerals("CPA-37 and acme-chg-0010 and acme-adscamp-000337", set(), ids=known) == ["37"]
    assert free_numerals("spend-rose-by-731 dollars", set(), ids=known) == ["731"]  # ID-shaped but not a real ID


def test_wrong_handle_in_from_to_is_caught(acme):
    """The flagship transcript said 'from $35.77 to +$25.19': the second handle was the change."""
    ctx, out = acme
    s = out["steps"]["2_decompose_by_campaign"]["summary"]
    a, change = (s[k].split("[")[1].rstrip("]") for k in ("A", "change"))
    ans = good_answer(out, attribution(ctx, out))
    ans.findings.append(f"Cost per conversion went from [[{a}]] to [[{change}]] more per conversion.")
    problems = " ".join(verify_answer(ans, ctx.ledger).problems)
    assert f"from [[{a}]] to [[{change}]]" in problems and "change" in problems


def test_unit_after_handle_is_caught(acme):
    ctx, out = acme
    ans = good_answer(out, attribution(ctx, out))
    ans.findings.append(f"CPA rose [[{handles(out)[0]['pct_change']}]]% [E2].")
    assert any("after a handle" in p for p in verify_answer(ans, ctx.ledger).problems)


def test_change_overlapping_tracking_cannot_be_ruled_out(make_ctx):
    """globex-chg-0009 (landing page) and globex-chg-0008 (tracking) happened the same morning."""
    ctx = make_ctx("globex")
    out = analysis.investigate_metric_change(ctx, "globex")
    e = out["steps"]["2_decompose_by_campaign"]["evidence_id"]
    ans = Answer(headline=f"CPA rose [{e}].", causes=[Cause(
        cause="Landing page change globex-chg-0009", label="ruled_out", evidence=f"Not it [{e}].",
        evidence_ids=[e])])
    problems = " ".join(verify_answer(ans, ctx.ledger).problems)
    assert "globex-chg-0009 cannot be ruled_out" in problems and "globex-chg-0008" in problems


def test_ruled_out_overlap_is_shown_not_blocked(acme):
    """A ruled-out change that overlaps a non-tracking change is allowed; the overlap flag is always rendered."""
    ctx, out = acme
    e = out["steps"]["2_decompose_by_campaign"]["evidence_id"]
    ans = good_answer(out, attribution(ctx, out))
    ans.causes.append(Cause(cause="Negative keyword acme-chg-0012", label="ruled_out",
                            evidence=f"Too small [{e}].", evidence_ids=[e]))
    assert verify_answer(ans, ctx.ledger).ok
    md = render_answer(ans, ctx.ledger, ctx.meta, turn_evidence_ids=set(ctx.ledger.evidence))
    assert "OVERLAPPING_CHANGES" in md and "acme-chg-0012" in md


def test_brief_answer_drops_tables_but_keeps_flags_and_sources(acme):
    ctx, out = acme
    ans = good_answer(out, attribution(ctx, out))
    ans.detail = "brief"
    md = render_answer(ans, ctx.ledger, ctx.meta, turn_evidence_ids=set(ctx.ledger.evidence))
    assert "How the change breaks down" not in md and "What to tell the client" not in md
    assert "### Sources" in md and "Supported" in md


# ---- the allow-list must reject every one of these, and accept the false positives ----
@pytest.mark.parametrize("text", [
    "Conversions fell by 14 and CPA rose 22 points last week.",
    "Generic lost 12 conversions while Brand lost 05.",
    "CPA is now $30 above the target.",
    "Brand spend dropped by $220.",
    "Conversion rate fell .7 pp and CPC rose $.21.",
    "Search clicks fell by a total of 1985.",
    "It lasted for 37 days.",
    "The peak was on Dec 37.",
    "Brand RSA #37 changed.",
    "Spend was $2026 last week.",
    "Clicks fell by 5k.",
])
def test_bypasses_are_caught_a(acme, text):
    ctx, _ = acme
    assert free_numerals(text, known_phrases(ctx.ledger), {"2026"}), text


@pytest.mark.parametrize("text", [
    "Brand now delivers one in three Search conversions.",
    "Generic CPA is nearly double its usual level.",
    "About a sixth of the rise, roughly a dozen conversions.",
])
def test_number_words_are_caught_a(text):
    from app.verify import number_words
    assert number_words(text), text


@pytest.mark.parametrize("text", [
    "Between Dec 1-6 and Nov 23-29, in weeks 48 and 49 of 2026.",
    "Google Ads account 123-456-7890 and GA4 properties/410001.",
    "The change was on the 1st of December, 2026, at 09:05 EST, for 7 days.",
    "The counting change can cause double-counting; Brand RSA #3 was edited.",
    "Generic moved from TARGET_CPA (target 30.00) to MAXIMIZE_CLICKS (acme-chg-0010, chg-0005/-0006).",
    "The only campaign is INITECH-CANARY-7f3a9c, so the breakdown is trivial.",  # a live false positive
    "A = 2026-11-23..11-29 vs B = 2026-11-30..12-06; bids changed on 16, 18 and 20 Nov.",  # live false positives
])
def test_false_positives_are_allowed_a(acme, text):
    from app.verify import number_words
    ctx, _ = acme
    phrases = known_phrases(ctx.ledger, {"123-456-7890", "properties/410001"})
    assert free_numerals(text, phrases, {"2026"}, known_ids(ctx.ledger)) == [] and number_words(text) == [], text


def test_change_values_have_handles(acme):
    ctx, out = acme
    events = {e["change_event_id"]: e for e in out["steps"]["6_change_history"]["events"]}
    budget = events["acme-chg-0011"]
    assert budget["old_value_figure"].startswith("$300.00 [F") and budget["new_value_figure"].startswith("$220.00 [F")


def test_non_default_periods_are_printed(acme):
    """A figure from a before/after window carries that window in the rendered answer."""
    ctx, out = acme
    impact = out["steps"]["7_impact_acme-chg-0010"]
    h = impact["table"]["rows"][0][2].split("[")[1].rstrip("]")
    from app.render import substitute
    text = substitute(f"Generic cost per day was [[{h}]] before the change.", ctx.ledger)
    assert "before 2026-11-24 to 2026-11-30 vs after 2026-12-02 to 2026-12-06" in text


def test_a_shared_share_alone_cannot_support_a_cause(make_ctx):
    """globex: the landing-page change's only share is shared with the tracking change, so it cannot be
    labelled supported; the tracking change has its own rows (Brand and Services) and can."""
    ctx = make_ctx("globex")
    out = analysis.investigate_metric_change(ctx, "globex")
    e = out["steps"]["2_decompose_by_campaign"]["evidence_id"]
    attr = analysis.attribute_causes(ctx, "globex", e, ["globex-chg-0008", "globex-chg-0009"])
    shared = next(v for k, v in attr["by_cause"].items() if "+" in k)["contribution"].split("[")[1].rstrip("]")
    own = attr["by_cause"]["globex-chg-0008"]["contribution"].split("[")[1].rstrip("]")
    ga4 = out["steps"]["8_ads_vs_ga4"]["evidence_id"]
    lp = Cause(cause="Landing page change globex-chg-0009", label="supported", contribution=f"[[{shared}]]",
               evidence=f"GA4 /pricing fell [{ga4}].", evidence_ids=[ga4])
    tr = Cause(cause="Counting change globex-chg-0008", label="supported", contribution=f"[[{own}]]",
               evidence=f"Ads fell more than GA4 [{ga4}].", evidence_ids=[ga4])
    problems = " ".join(verify_answer(Answer(headline=f"CPA rose [{e}].", causes=[lp, tr]), ctx.ledger).problems)
    assert "causes[0]" in problems
    # and since the two changes overlap and one is a tracking change, neither can be supported at all
    assert "globex-chg-0008 cannot be supported" in problems


def test_ruled_out_change_cannot_keep_a_share(acme):
    ctx, out = acme
    e = out["steps"]["2_decompose_by_campaign"]["evidence_id"]
    attr = analysis.attribute_causes(ctx, "acme", e, ["acme-chg-0010", "acme-chg-0011", "acme-chg-0009"])
    ans = good_answer(out, attr)
    ans.causes.append(Cause(cause="Ad copy acme-chg-0009", label="ruled_out", evidence=(
        f"Before acme-chg-0011, and Brand CPC was flat [{e}]."), evidence_ids=[e]))
    assert any("acme-chg-0009 is ruled_out but still has a share" in p for p in verify_answer(ans, ctx.ledger).problems)


# ---- more bypasses and allowed wording ----
@pytest.mark.parametrize("text", [
    "Generic CPA rose 37pct.", "It rose 37percent.", "CPA hit $54USD.", "CPC fell 120bps.", "About 40ish conversions.",
    "It took 45 days to show its full effect.", "spend-rose-by-731 dollars", "It rose ³⁷%.", "Brand lost 0450 conversions.",
    "We saw 2026-17-79 dollars.", "The ratio moved to 10:90.", "Brand lost 2026 clicks.",
])
def test_bypasses_are_caught_c(acme, text):
    ctx, _ = acme
    assert free_numerals(text, known_phrases(ctx.ledger), {"2026"}, known_ids(ctx.ledger)), text


@pytest.mark.parametrize("text", ["nine tenths of the rise", "it rose sevenfold", "three of every four lost conversions"])
def test_number_words_are_caught_c(text):
    from app.verify import number_words
    assert number_words(text), text


@pytest.mark.parametrize("text", ["Ads ran 24/7.", "Headline 2 changed.", "A third-party tag fired.",
                                  "It was half the week.", "A double-digit rise.", "Generic is one of two drivers.",
                                  "The later negative keyword (0012) came after the rise."])
def test_false_positives_are_allowed_c(acme, text):
    from app.verify import number_words
    ctx, _ = acme
    assert free_numerals(text, known_phrases(ctx.ledger), {"2026"}, known_ids(ctx.ledger)) == [], text
    assert number_words(text) == [], text


def test_web_phrases_cannot_split_a_date(make_ctx):
    """A live false positive: the web phrase 'Friday 2026' was removed first and split '2026-11-27'."""
    ctx = make_ctx("acme")
    analysis.decompose_metric_change(ctx, "acme")
    ctx.ledger.new_evidence("search_public_context", {"query": "x"}, kind="web",
                            strings=["Black Friday 2026 deals guide"])
    ans = Answer(headline="No public event explains it.",
                 public_context=[PublicContextItem(summary="Black Friday 2026 is Friday 2026-11-27; not 2025.",
                                                   relevance="Timing only.", evidence_ids=["W1"])])
    assert verify_answer(ans, ctx.ledger).ok, verify_answer(ans, ctx.ledger).problems


def test_public_context_numbers_must_match_whole_tokens(make_ctx):
    ctx = make_ctx("acme")
    ctx.ledger.new_evidence("search_public_context", {"query": "x"}, kind="web", strings=["Outage at 13:45 UTC"])
    ans = Answer(headline="No outage affected the account.",
                 public_context=[PublicContextItem(summary="Conversions fell 13.", relevance="None.",
                                                   evidence_ids=["W1"])])
    assert any("'13'" in p for p in verify_answer(ans, ctx.ledger).problems)


def test_handle_must_match_the_noun_after_it(acme):
    ctx, out = acme
    cost = out["steps"]["2_decompose_by_campaign"]["summary"]["B"].split("[")[1].rstrip("]")  # a CPA in $
    ans = good_answer(out, attribution(ctx, out))
    ans.findings.append(f"Brand lost [[{cost}]] conversions per day [E2].")
    assert any("not a number of conversions" in p for p in verify_answer(ans, ctx.ledger).problems)
    ans.findings[-1] = f"Generic cost per day rose [[{cost}]] and conversions fell [E2]."  # a live false positive
    assert not any("not a number of" in p for p in verify_answer(ans, ctx.ledger).problems)


def test_one_by_cause_table_per_answer(make_ctx):
    """Running attribution once per change gave two 'supported' shares totalling 124%: now rejected."""
    ctx = make_ctx("globex")
    out = analysis.investigate_metric_change(ctx, "globex")
    e = out["steps"]["2_decompose_by_campaign"]["evidence_id"]
    ga4 = out["steps"]["8_ads_vs_ga4"]["evidence_id"]
    a1 = analysis.attribute_causes(ctx, "globex", e, ["globex-chg-0008"])
    a2 = analysis.attribute_causes(ctx, "globex", e, ["globex-chg-0009"])
    h = lambda a, k: a["by_cause"][k]["contribution"].split("[")[1].rstrip("]")  # noqa: E731
    causes = [Cause(cause=f"Change {k}", label="supported", contribution=f"[[{h(a, k)}]]", evidence=f"[{ga4}]",
                    evidence_ids=[ga4]) for a, k in ((a1, "globex-chg-0008"), (a2, "globex-chg-0009"))]
    problems = " ".join(verify_answer(Answer(headline=f"CPA rose [{e}].", causes=causes), ctx.ledger).problems)
    assert "cites 2 by-cause tables" in problems


def test_rejection_points_at_the_offending_text(acme):
    ctx, out = acme
    ans = good_answer(out, attribution(ctx, out))
    ans.client_message = f"Cost per conversion rose from [[{handles(out)[0]['A']}]]; we count 1 conversion per click."
    msg = " ".join(verify_answer(ans, ctx.ledger).problems)
    assert "'1' (in \"…" in msg and "count 1 conversion" in msg


# ---- more bypasses and allowed wording ----
@pytest.mark.parametrize("text", [
    "Black Friday 2026 fell in the comparison week.", "Over a 14-day window.", "Spend in Q4 2026.",
    "The top 10 keywords.", "Within 24 hours.", "Over the last 8 weeks.", "It was live for 5 of the 7 days.",
])
def test_false_positives_are_allowed_d(acme, text):
    ctx, _ = acme
    assert free_numerals(text, known_phrases(ctx.ledger), {"2026"}, known_ids(ctx.ledger)) == [], text


@pytest.mark.parametrize("text", ["It rose ½ as much.", "It hit 3e2."])
def test_bypasses_are_caught_d(text):
    assert free_numerals(text, set(), {"2026"}), text


def test_handle_misuse_is_caught_d(acme):
    from app.verify import number_words
    ctx, out = acme
    s = out["steps"]["2_decompose_by_campaign"]["summary"]
    pct = s["pct_change"].split("[")[1].rstrip("]")  # +37.4%
    clicks = next(f.id for f in ctx.ledger.facts.values() if f.label.endswith("clicks · A"))
    assert number_words("about half the rise")
    for text, expect in [(f"CPA fell [[{pct}]] [E2].", "contradicts the figure's sign"),
                         (f"It was [[{pct}]]k [E2].", "after a handle"),
                         (f"Spend was [[{pct}]] times higher [E2].", "after a handle"),
                         (f"Brand lost [[{pct}]] paid conversions [E2].", "not a number of conversions")]:
        ans = good_answer(out, attribution(ctx, out))
        ans.findings.append(text)
        assert any(expect in p for p in verify_answer(ans, ctx.ledger).problems), text
    ans = good_answer(out, attribution(ctx, out))
    ans.findings.append(f"Brand had [[{clicks}]] paid clicks [E1].")
    assert not any("not a number of" in p for p in verify_answer(ans, ctx.ledger).problems)


def test_a_driver_that_is_not_a_change_can_be_supported(acme):
    """The brief's own example: 'the brand campaign lost impression share' is a finding with no change event."""
    ctx, out = acme
    d = out["steps"]["2_decompose_by_campaign"]
    brand = d["table"]["rows"][1][-2].split("[")[1].rstrip("]")
    ans = good_answer(out, attribution(ctx, out))
    ans.causes.append(Cause(cause="Search - Brand lost impression share to budget", label="supported",
                            contribution=f"[[{brand}]]", evidence=f"Budget-lost share rose [{d['evidence_id']}].",
                            evidence_ids=[d["evidence_id"]]))
    assert verify_answer(ans, ctx.ledger).ok, verify_answer(ans, ctx.ledger).problems


# ---- more bypasses and allowed wording ----
def test_date_next_to_a_handle_must_match_it(make_ctx):
    """transcript 02 said '1.08 on 29 November' but 1.08 was the 23 November ratio."""
    ctx = make_ctx("globex")
    out = analysis.ads_ga4_crosscheck(ctx, "globex")
    day = {r[0]: r[3].split("[")[1].rstrip("]") for r in out["daily"]["rows"]}
    ans = Answer(headline=f"The ratio was [[{day['2026-11-23']}]] on 29 November [{out['evidence_id']}].")
    assert any("not 29 Nov" in p for p in verify_answer(ans, ctx.ledger).problems)
    ans = Answer(headline=f"The ratio was [[{day['2026-11-29']}]] on 29 November [{out['evidence_id']}].")
    assert not any("not 29" in p for p in verify_answer(ans, ctx.ledger).problems)


def test_from_to_must_be_same_metric_in_order(acme):
    ctx, out = acme
    s = {k: v.split("[")[1].rstrip("]") for k, v in out["steps"]["2_decompose_by_campaign"]["summary"].items()}
    ans = good_answer(out, attribution(ctx, out))
    ans.findings.append(f"Search CPA fell from [[{s['B']}]] to [[{s['A']}]] [E2].")
    assert any("from period B back to period A" in p for p in verify_answer(ans, ctx.ledger).problems)
    cpc_a = next(f.id for f in ctx.ledger.facts.values() if f.label == "Search - Generic · cpc · A")
    cpa_b = next(f.id for f in ctx.ledger.facts.values() if f.label == "Search - Generic · cost_per_conversion · B")
    ans = good_answer(out, attribution(ctx, out))
    ans.findings.append(f"Generic cost per conversion went from [[{cpc_a}]] to [[{cpa_b}]] [E1].")
    assert any("compares different figures" in p for p in verify_answer(ans, ctx.ledger).problems)


def test_seasonality_needs_independent_evidence(acme):
    ctx, out = acme
    e = out["steps"]["2_decompose_by_campaign"]["evidence_id"]
    ans = good_answer(out, attribution(ctx, out))
    ans.causes.append(Cause(cause="Seasonality after Cyber Monday", label="supported", contribution="[[F121]]",
                            evidence=f"Timing [{e}].", evidence_ids=[e]))
    assert any("seasonality, demand or competition" in p for p in verify_answer(ans, ctx.ledger).problems)


def test_currency_code_glued_to_a_number_is_a_figure():
    assert free_numerals("CPA rose to USD17.79.", set()) == ["17.79"]
