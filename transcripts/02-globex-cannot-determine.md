# Transcript — session `tr-globex-01` (client `globex`)

_Created 2026-12-12T23:43:05+00:00_


---

## Turn 1 (completed, model claude-sonnet-5-5, 4 LLM calls, $0.1422)

**Account manager:** Cost per conversion on the Search campaigns rose sharply last week. What happened, and what should we tell the client?

**Agent progress (streamed):**

- _Working on it (model claude-sonnet-5-5; 0 earlier messages in context)._
- _Thinking (model step 1)…_
- tool call `investigate_metric_change` `{"client_id": "globex", "metric": "cost_per_conversion"}`
- _investigate: 1_campaign_metrics_
- _investigate: 2_decompose_by_campaign_
- _investigate: 3_decompose_by_device_
- _investigate: 4_decompose_by_keyword_
- _investigate: 5_weekly_trend_
- _investigate: 6_change_history_
- _investigate: 7_impact_globex-chg-0008_
- _investigate: 7_impact_globex-chg-0009_
- _investigate: 7_impact_globex-chg-0005_
- _investigate: 7_impact_globex-chg-0006_
- _investigate: 7_impact_globex-chg-0007_
- _investigate: 8_ads_vs_ga4_
- _investigate: 9_ga4_paid_landing_pages_
  - result: evidence E1, E2, E3, E4, E5, E6, E7, E8, E9, E10, E11, E12, E13; 8 flag(s)
- _Thinking (model step 2)…_
- tool call `attribute_causes` `{"client_id": "globex", "decomposition_evidence_id": "E2", "change_event_ids": ["globex-chg-0008", "globex-chg-0009"]}`
  - result: evidence E14
- _Thinking (model step 3)…_
- verification attempt 1: **REJECTED** (54 figures, 13 citations)
  - caught: findings[3]: figures typed without a tool behind them: '38%' (in "… So the share is roughly 38% to 78%. [E14]…"), '78%' (in "… share is roughly 38% to 78%. [E14]…"). Replace each with the [[F#]] handle of a tool result (change values have handles too), or call a tool to compute it. Write small counts and durations in words.
  - caught: findings[4]: [[F713]] is '/pricing · sessions · % change' (-85.2%), not a number of sessions; cite the handle for that figure.
  - caught: causes[0].contribution: figures typed without a tool behind them: '38%' (in "…at as a range of roughly 38% to 78%. Approx…"), '78%' (in "… range of roughly 38% to 78%. Approximate.…"). Replace each with the [[F#]] handle of a tool result (change values have handles too), or call a tool to compute it. Write small counts and durations in words.
  - caught: gaps_and_assumptions[2]: figures typed without a tool behind them: '38%' (in "… The two methods differ (38% vs 78% for tra…"), '78%' (in "…o methods differ (38% vs 78% for tracking),…"). Replace each with the [[F#]] handle of a tool result (change values have handles too), or call a tool to compute it. Write small counts and durations in words.
  - caught: causes[0]: globex-chg-0008 cannot be supported: it overlaps globex-chg-0009 and one of them is a conversion-tracking change, so the data cannot separate them. Label it cannot_be_determined and give its share as a range.
- _Thinking (model step 4)…_
- verification attempt 2: **passed** (53 figures, 13 citations)

**Agent answer:**

## Search cost per conversion rose from **$46.87** to **$63.77** (**+$16.90**, **+36.1%**) while spend was flat (**-0.5%**) and clicks were flat (**-0.6%**). The rise comes from fewer reported conversions (**-26.9%**), not from costlier clicks. The timing points to the 1 December conversion-counting change (globex-chg-0008) and the Generic landing-page change (globex-chg-0009) made the same morning. The data cannot separate the two. [E2][E1]

_Client: Globex Software (globex) · Google Ads 987-654-3210 · GA4 properties/520002 · currency USD_

The jump is well outside normal variation. Weekly cost per conversion held between **$46.87** and **$49.92** for the previous seven weeks, and the latest week is **+31.1%** against their mean. The comparison week was the lowest of the seven (**$46.87**), so the week-over-week figure overstates the change a little. [E5] _(E5: complete weeks 2026-10-12 to 2026-12-06)_

Cost per click did not move (**$2.15** to **$2.15**) and click volume was flat. The driver is conversion rate, which fell from **4.6%** to **3.4%**. By campaign, Brand contributed **+$12.52** (**74.1%** of the change), Generic **+$3.24** (**19.2%**) and Services **+$1.14** (**6.7%**). Almost all of each campaign's contribution is the conversion-rate effect (**+$12.43** Brand, **+$3.82** Generic). The pattern is the same on desktop and mobile. [E1][E2][E3]

Conversion counting changed on 1 December. The 'Purchase (Trial Start)' action went from MANY_PER_CLICK to ONE_PER_CLICK (globex-chg-0008). Daily Ads-to-GA4 conversion ratios were around **1.08** to **1.09** before the change and about **0.92** to **0.95** after it. Ads conversions fell **-26.8%** against **-18.6%** for GA4 google / cpc, a gap of **-8.2 pp**. That gap is what a counting change would produce. [E6][E12]

Attribution by cause, comparing 23-29 Nov with 30 Nov-6 Dec: the counting change acts alone through Brand and Services conversion rate. It accounts for **+$13.26**, about **78%** of the rise. The second method (undoing only that change) gives **38%**, so the tracking share lies between **38%** and **78%**. Both figures are approximate. [E14]

Generic combines the counting change and the landing-page change (globex-chg-0009: final URL /pricing to /pricing-v2). Together they account for **+$3.82**, about **23%** of the rise, or **28%** by the second method. Little is left unexplained (**-$0.17**). GA4 does not see Ads counting changes, so it can test the page change. Paid sessions on /pricing changed by **-85.2%** as traffic moved to /pricing-v2, and the changed pages' conversion rate fell from **4.1%** to **2.3%**. Other pages held (**4.1%** to **4.0%**), and these pages carry **82.7%** of the fall in GA4 paid key events. This suggests the new page converts worse. The before/after check against other Search campaigns is inconclusive, because they fell by a similar amount (**-2.2 pp** difference in cost per conversion). [E8][E13] [E14] _(E8: before 2026-11-24 to 2026-11-30 vs after 2026-12-02 to 2026-12-06 (around globex-chg-0009))_

The three earlier Generic bid and target-CPA edits (globex-chg-0005, -0006, -0007) all happened before the comparison week. In their own seven-day windows, Generic cost per conversion moved by only **+3.6%**, **+0.7%** and **-1.3%**. They do not explain the 30 Nov-6 Dec jump. Change history shows a possible duplicate or missing event around globex-chg-0006. [E6][E9][E10][E11] _(E9: before 2026-11-09 to 2026-11-15 vs after 2026-11-17 to 2026-11-23 (around globex-chg-0005); E10: before 2026-11-11 to 2026-11-17 vs after 2026-11-19 to 2026-11-25 (around globex-chg-0006); E11: before 2026-11-13 to 2026-11-19 vs after 2026-11-21 to 2026-11-27 (around globex-chg-0007))_

### Suspected causes

| Suspected cause | Label | Contribution | Evidence |
|---|---|---|---|
| globex-chg-0008: conversion counting changed from MANY_PER_CLICK to ONE_PER_CLICK on 1 Dec | **Cannot be determined** | Between **38%** (second method) and **78%** (by-cause table, **+$13.26**) of the rise, comparing 30 Nov-6 Dec with 23-29 Nov. Approximate. | E6, E7, E12, E14 |
| globex-chg-0009: Generic RSA final URL changed from /pricing to /pricing-v2 | **Cannot be determined** | Shared with globex-chg-0008 on Generic: **+$3.82**, about **23%** of the rise (second estimate **28%**). It cannot be split from the counting change. Not explained by any change: **-$0.17**. | E8, E13, E14 |
| Generic bid and target changes (globex-chg-0005, -0006, -0007) | **Ruled out** | No meaningful share of the change. | E9, E10, E11, E2 |
| Higher CPC or budget-limited impression share | **Ruled out** | CPC effects are tiny in the by-campaign factor split (for example **+$0.12** for Brand). | E1, E2 |

- **Cannot be determined — globex-chg-0008: conversion counting changed from MANY_PER_CLICK to ONE_PER_CLICK on 1 Dec:** It lines up with the step down in Ads conversions from 1 Dec. Ads and GA4 diverge by **-8.2 pp**, and the Ads/GA4 ratio dropped from about **1.08** to about **0.90**. This makes it a very likely contributor. But it is account-wide with no unaffected control, and it overlaps the landing-page change globex-chg-0009 on Generic, so the data cannot separate them. A tracking change also means reported before and after conversions are not like-for-like. [E12]
- **Cannot be determined — globex-chg-0009: Generic RSA final URL changed from /pricing to /pricing-v2:** GA4 paid traffic shows the changed pages' conversion rate falling from **4.1%** to **2.3%** while other pages held, so a real conversion problem on the new page is plausible. It overlaps the tracking change by about two hours, and its only share in the by-cause table is shared with globex-chg-0008. The Ads before/after cannot separate it, since the other Search campaigns fell similarly (**-2.2 pp**). [E13][E8] _(E8: before 2026-11-24 to 2026-11-30 vs after 2026-12-02 to 2026-12-06 (around globex-chg-0009))_
- **Ruled out — Generic bid and target changes (globex-chg-0005, -0006, -0007):** All three predate the comparison week. Their own before/after windows show only small shifts in Generic cost per conversion (**+3.6%**, **+0.7%**, **-1.3%**). The jump happened a week or more later, and CPC was unchanged in the affected week (**+0.2%**). [E9][E10][E11][E1] _(E9: before 2026-11-09 to 2026-11-15 vs after 2026-11-17 to 2026-11-23 (around globex-chg-0005); E10: before 2026-11-11 to 2026-11-17 vs after 2026-11-19 to 2026-11-25 (around globex-chg-0006); E11: before 2026-11-13 to 2026-11-19 vs after 2026-11-21 to 2026-11-27 (around globex-chg-0007))_
- **Ruled out — Higher CPC or budget-limited impression share:** CPC was flat (**+0.2%**), budget-lost impression share was unchanged (**0.0 pp**) and clicks were flat (**-0.6%**). The decomposition shows the conversion-rate effect dominating. [E1]

### How the change breaks down

**Change in cost_per_conversion by cause (from E2)**

| cause | assumed to act through | contribution | share of change | second estimate |
|---|---|---|---|---|
| globex-chg-0008 (tracking, Purchase (Trial Start)) | Search - Brand · conversion rate, Search - Services · conversion rate | +$13.26 | 78% | 38% |
| Shared by globex-chg-0008 + globex-chg-0009 (cannot be split) | Search - Generic · conversion rate | +$3.82 | 23% | 28% |
| Not explained by any listed change | everything else | -$0.17 | -1% |  |
| Rounding remainder (display only) |  | -$0.01 |  |  |
| TOTAL CHANGE |  | +$16.90 | 100% |  |

_[E14] ASSUMPTION: each kind of change acts through fixed parts of its campaign's contribution (bidding: click volume, CPC, conversion rate; budget: click volume; keyword: click volume; status: click volume, CPC, conversion rate; landing_page: conversion rate; ad: conversion rate; tracking: conversion rate; uncategorised: click volume, CPC, conversion rate; tracking on every campaign). Under that assumption, contribution = sum of those cells of the exact midpoint split, and not explained = total change minus all attributed cells, so the rows add up to the total. Cells claimed by two changes are shown as shared; a cell that moved against the overall change is never credited. Second estimate: for a conversion-tracking change, measured from the data as the change in the metric if Google Ads conversions had moved like GA4 Google Ads-paid key events (GA4 does not see Ads counting changes); for other changes, only that change's cells put back to period A (same assumption, different arithmetic). Second estimates do not add up. Week B is not split into days before and after each change._

**Contribution to the change in cost_per_conversion by campaign**

| segment | cost A | cost B | conversions A | conversions B | contribution | share of change |
|---|---|---|---|---|---|---|
| Search - Brand | $1,665.44 | $1,689.82 | 157.59 | 115.81 | +$12.52 | 74.1% |
| Search - Generic | $6,952.07 | $6,813.94 | 46.58 | 33.08 | +$3.24 | 19.2% |
| Search - Services | $1,484.73 | $1,551.37 | 11.39 | 8.79 | +$1.14 | 6.7% |
| Rounding remainder (display only) |  |  |  |  | $0.00 |  |
| TOTAL CHANGE |  |  |  |  | +$16.90 | 100.0% |

**Factor split of each segment's contribution to cost_per_conversion**

| segment | click volume effect | CPC effect | conversion-rate effect | total |
|---|---|---|---|---|
| Search - Brand | -$0.03 | +$0.12 | +$12.43 | +$12.52 |
| Search - Generic | -$0.41 | -$0.16 | +$3.82 | +$3.24 |
| Search - Services | +$0.10 | +$0.22 | +$0.83 | +$1.14 |

_[E2] cost_per_conversion = sum(cost) / sum(conversions). Contribution of segment s = dcost_s x (1/conversions_A + 1/conversions_B)/2 - dconversions_s x (cost_A + cost_B) / (2 x conversions_A x conversions_B), times 1. This is an exact identity: contributions sum to the total change; only display rounding remains. Factor split per segment (midpoint weights, also exact): cost = clicks x CPC and conversions = clicks x conversion rate, giving click-volume, CPC and conversion-rate effects._

### Gaps, assumptions and data-quality flags

- Conversion tracking changed within the compared weeks (globex-chg-0008), so Ads conversions and cost per conversion before and after are not like-for-like. There is no unaffected control campaign, because the change is account-wide. [E6][E7]
- Ads and GA4 diverge (**-8.2 pp**). Neither is ground truth: GA4 does not see Ads counting changes, but GA4 paid key events also fell (**-18.6%**), driven mostly by the pricing pages. [E12][E13]
- The landing-page change and the tracking change overlap on 1 Dec, so their effects on Generic are shared. Cause shares come from attribution assumptions about how each kind of change acts and are approximate. The two methods differ for tracking (**38%** vs **78%**), so we give a range. [E14]
- The comparison week was unusually low (the lowest of the last seven), which exaggerates the week-over-week change. The change is still large against the mean (**+31.1%**). [E5] _(E5: complete weeks 2026-10-12 to 2026-12-06)_
- Change history has a possible missing or duplicate event around globex-chg-0006. The Generic campaign link for globex-chg-0009 is inferred from the resource name. [E6]
- To resolve this we would need either a like-for-like conversion series (for example, the old counting basis applied to the new week) or a split test of /pricing against /pricing-v2. Neither is in the data.
- `COMPARISON_WEEK_EXTREME` (info, raised by code in [E5]): The comparison week (week before last) had the lowest cost_per_conversion of the previous 7 weeks, which exaggerates a week-over-week change; also compare with the mean.
- `TRACKING_CHANGE_IN_WINDOW` (high, raised by code in [E6]): globex-chg-0008 changed conversion tracking (COUNTING_TYPE: MANY_PER_CLICK → ONE_PER_CLICK) on 2026-12-01 03:12 EST, within the two compared periods (A or B). Reported Ads conversions before and after are not like-for-like.
- `LANDING_PAGE_CHANGE_IN_WINDOW` (info, raised by code in [E6]): globex-chg-0009 changed ad final URLs (https://globex.example/pricing → https://globex.example/pricing-v2) on 2026-12-01 05:40 EST.
- `CHANGE_HISTORY_INCONSISTENT` (info, raised by code in [E6]): Change history is internally inconsistent for globex-chg-0006: the old value does not match the previous change's new value (possible missing or duplicate events).
- `OVERLAPPING_CHANGES` (high, raised by code in [E7]): Other changes in the same window may confound globex-chg-0008: globex-chg-0009 (landing_page, Generic RSA #1, #2 (final URL), 2026-12-01 05:40 EST)
- `OVERLAPPING_CHANGES` (high, raised by code in [E8]): Other changes in the same window may confound globex-chg-0009: globex-chg-0008 (tracking, Purchase (Trial Start), 2026-12-01 03:12 EST)
- `OVERLAPPING_CHANGES` (high, raised by code in [E9]): Other changes in the same window may confound globex-chg-0005: globex-chg-0006 (bidding, Search - Generic, 2026-11-18 03:40 EST); globex-chg-0007 (bidding, Search - Generic, 2026-11-20 08:40 EST)
- `OVERLAPPING_CHANGES` (high, raised by code in [E10]): Other changes in the same window may confound globex-chg-0006: globex-chg-0005 (bidding, Search - Generic, 2026-11-16 08:41 EST); globex-chg-0007 (bidding, Search - Generic, 2026-11-20 08:40 EST)
- `OVERLAPPING_CHANGES` (high, raised by code in [E11]): Other changes in the same window may confound globex-chg-0007: globex-chg-0005 (bidding, Search - Generic, 2026-11-16 08:41 EST); globex-chg-0006 (bidding, Search - Generic, 2026-11-18 03:40 EST)
- `ADS_GA4_DIVERGENCE` (high, raised by code in [E12]): Google Ads conversions and GA4 google / cpc key events moved differently between the periods (gap -8.2 pp). Reported Ads conversions may be affected by tracking or attribution, or GA4 may be measuring differently; do not treat either as ground truth.
- `NON_PAID_MIX` (info, raised by code in [E12]): The change in non-paid GA4 key events is driven mainly by organic_search (56.8% of the non-paid change). Organic search, the best proxy for underlying demand, changed -7.5%. Do not read the non-paid total as a demand signal; name the channel.
- `GA4_NO_CAMPAIGN_DIMENSION` (info, raised by code in [E12]): GA4 data has no campaign dimension: SEARCH campaigns cannot be isolated in GA4, so GA4 google / cpc is compared with all Google Ads campaigns.
- `LANDING_PAGE_CONCENTRATION` (high, raised by code in [E13]): 82.7% of the change in GA4 Google Ads-paid key events is on the pages changed by globex-chg-0009 (/pricing + /pricing-v2): their conversion rate went 4.1% → 2.3%, other pages 4.1% → 4.0%. GA4 does not see Google Ads conversion-counting changes, so this is evidence about the landing-page change itself.

### What to tell the client

> Cost per conversion on Search rose last week, from **$46.87** to **$63.77**, with spend and clicks essentially unchanged. We changed a conversion-tracking setting on 1 December, so trial-start conversions are now counted once per click instead of every time they occur. That lowers the conversions Google Ads reports and raises the reported cost per conversion even if traffic quality is the same. So part of the rise is likely a reporting effect and not a real fall in performance. Google Ads reported conversions fell **-26.8%**, while GA4 paid key events fell **-18.6%**. The same morning we also pointed the Generic ads at the new pricing page. GA4 shows the pricing pages converting at **2.3%** against **4.1%** before, so there may be a real conversion issue there. We can't yet separate its effect from the tracking change. We recommend reviewing the new pricing page and reporting on a like-for-like counting basis. We will update you once we have a clean week of data.

_Comparison periods: current period B = 2026-11-30 to 2026-12-06, compared with A = 2026-11-23 to 2026-11-29._

### Sources

- **[E2]** `decompose_metric_change` (data) · params `{"client_id": "globex", "metric": "cost_per_conversion", "campaign_type": "SEARCH", "via": "investigate_metric_change", "segment_by": "campaign"}`
  - Filters: ads_campaign_daily; A = 2026-11-23 to 2026-11-29, B = 2026-11-30 to 2026-12-06; segment_by = campaign; campaign_type = SEARCH
  - Source ads_campaign_daily.row_id: globex-adscamp-000337..000342, globex-adscamp-000345..000350, globex-adscamp-000353..000358, globex-adscamp-000361..000366, globex-adscamp-000369..000374, globex-adscamp-000377..000382 (+8 more ranges) — 84 IDs
  - Calculation: cost_per_conversion = sum(cost) / sum(conversions). Contribution of segment s = dcost_s x (1/conversions_A + 1/conversions_B)/2 - dconversions_s x (cost_A + cost_B) / (2 x conversions_A x conversions_B), times 1. This is an exact identity: contributions sum to the total change; only display rounding remains. Factor split per segment (midpoint weights, also exact): cost = clicks x CPC and conversions = clicks x conversion rate, giving click-volume, CPC and conversion-rate effects.
  <details><summary>Query</summary>

```sql
SELECT "campaign_name", sum(impressions) AS impressions, sum(clicks) AS clicks, sum(cost) AS cost, sum(conversions) AS conversions, sum(conversions_value) AS conversions_value, count(*) AS n_rows, count(DISTINCT date) AS n_days, list(row_id ORDER BY row_id) AS row_ids , sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share END) AS eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_budget_lost_impression_share END) AS budget_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_rank_lost_impression_share END) AS rank_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions END) AS share_impressions FROM ads_campaign_daily WHERE date BETWEEN '2026-11-23' AND '2026-11-29' AND upper(campaign_type) = upper('SEARCH') GROUP BY "campaign_name" ORDER BY "campaign_name"
-- +1 more query of the same form (other period / group); all SQL: GET /sessions/tr-globex-01/evidence/E2?client_id=<client>
```
</details>
- **[E1]** `ads_campaign_metrics` (data) · params `{"client_id": "globex", "group_by": "campaign", "campaign_type": "SEARCH", "via": "investigate_metric_change"}`
  - Filters: ads_campaign_daily; A = 2026-11-23 to 2026-11-29, B = 2026-11-30 to 2026-12-06; campaign_type = SEARCH
  - Source ads_campaign_daily.row_id: globex-adscamp-000337..000342, globex-adscamp-000345..000350, globex-adscamp-000353..000358, globex-adscamp-000361..000366, globex-adscamp-000369..000374, globex-adscamp-000377..000382 (+8 more ranges) — 84 IDs
  - Calculation: Sums per group and period in SQL; ratios computed in Python Decimal from the sums (cost/conversions, cost/clicks, conversions/clicks, clicks/impressions); impression share = impressions / eligible impressions.
  <details><summary>Query</summary>

```sql
SELECT "campaign_name", sum(impressions) AS impressions, sum(clicks) AS clicks, sum(cost) AS cost, sum(conversions) AS conversions, sum(conversions_value) AS conversions_value, count(*) AS n_rows, count(DISTINCT date) AS n_days, list(row_id ORDER BY row_id) AS row_ids , sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share END) AS eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_budget_lost_impression_share END) AS budget_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_rank_lost_impression_share END) AS rank_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions END) AS share_impressions FROM ads_campaign_daily WHERE date BETWEEN '2026-11-23' AND '2026-11-29' AND upper(campaign_type) = upper('SEARCH') GROUP BY "campaign_name" ORDER BY "campaign_name"
-- +1 more query of the same form (other period / group); all SQL: GET /sessions/tr-globex-01/evidence/E1?client_id=<client>
```
</details>
- **[E5]** `weekly_trend` (data) · params `{"client_id": "globex", "metric": "cost_per_conversion", "campaign_type": "SEARCH", "via": "investigate_metric_change"}`
  - Filters: ads_campaign_daily; complete Mon-Sun weeks 2026-10-12 to 2026-12-06; campaign_type = SEARCH
  - Source ads_campaign_daily.row_id: globex-adscamp-000001..000006, globex-adscamp-000009..000014, globex-adscamp-000017..000022, globex-adscamp-000025..000030, globex-adscamp-000033..000038, globex-adscamp-000041..000046 (+50 more ranges) — 336 IDs
  - Calculation: cost_per_conversion per complete week from weekly sums; week-over-week % changes; range of the weeks before the latest week.
  <details><summary>Query</summary>

```sql
SELECT sum(impressions) AS impressions, sum(clicks) AS clicks, sum(cost) AS cost, sum(conversions) AS conversions, sum(conversions_value) AS conversions_value, count(*) AS n_rows, count(DISTINCT date) AS n_days, list(row_id ORDER BY row_id) AS row_ids , sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share END) AS eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_budget_lost_impression_share END) AS budget_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_rank_lost_impression_share END) AS rank_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions END) AS share_impressions FROM ads_campaign_daily WHERE date BETWEEN '2026-10-12' AND '2026-10-18' AND upper(campaign_type) = upper('SEARCH')
-- +1 more query of the same form (other period / group); all SQL: GET /sessions/tr-globex-01/evidence/E5?client_id=<client>
```
</details>
- **[E12]** `ads_ga4_crosscheck` (data) · params `{"client_id": "globex", "via": "investigate_metric_change"}`
  - Filters: A = 2026-11-23 to 2026-11-29, B = 2026-11-30 to 2026-12-06; Google Ads conversions (all campaigns and SEARCH only) vs GA4 key events split by traffic class and non-paid channel (google_ads_paid = source 'google' with medium cpc/ppc/paid; other_paid = other paid mediums (e.g. bing/cpc, paid_social, display); non_paid = organic, (direct)/none, referral, email, social; anything else = unclassified; non_paid is split into channels organic_search (medium organic), direct, email, referral and other_non_paid). GA4 has no campaign dimension, so GA4 google / cpc is compared with ALL Google Ads campaigns.
  - Source ads_campaign_daily.row_id: globex-adscamp-000337..000448 — 112 IDs
  - Source ga4_source_medium.row_id: globex-ga4sm-000253..000336 — 84 IDs
  - Calculation: Period sums; % change A→B; gap = Ads % change minus GA4 google_ads_paid % change; daily ratio of Ads conversions to GA4 google_ads_paid key events.
  <details><summary>Query</summary>

```sql
SELECT sum(impressions) AS impressions, sum(clicks) AS clicks, sum(cost) AS cost, sum(conversions) AS conversions, sum(conversions_value) AS conversions_value, count(*) AS n_rows, count(DISTINCT date) AS n_days, list(row_id ORDER BY row_id) AS row_ids , sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share END) AS eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_budget_lost_impression_share END) AS budget_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_rank_lost_impression_share END) AS rank_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions END) AS share_impressions FROM ads_campaign_daily WHERE date BETWEEN '2026-11-23' AND '2026-11-29'
-- +21 more queries of the same form (other period / group); all SQL: GET /sessions/tr-globex-01/evidence/E12?client_id=<client>
```
</details>
- **[E14]** `attribute_causes` (data) · params `{"client_id": "globex", "decomposition_evidence_id": "E2", "change_event_ids": ["globex-chg-0008", "globex-chg-0009"]}`
  - Filters: cells of E2 (ads_campaign_daily; A = 2026-11-23 to 2026-11-29, B = 2026-11-30 to 2026-12-06; segment_by = campaign; campaign_type = SEARCH)
  - Source ads_campaign_daily.row_id: globex-adscamp-000337..000342, globex-adscamp-000345..000350, globex-adscamp-000353..000358, globex-adscamp-000361..000366, globex-adscamp-000369..000374, globex-adscamp-000377..000382 (+8 more ranges) — 84 IDs
  - Calculation: ASSUMPTION: each kind of change acts through fixed parts of its campaign's contribution (bidding: click volume, CPC, conversion rate; budget: click volume; keyword: click volume; status: click volume, CPC, conversion rate; landing_page: conversion rate; ad: conversion rate; tracking: conversion rate; uncategorised: click volume, CPC, conversion rate; tracking on every campaign). Under that assumption, contribution = sum of those cells of the exact midpoint split, and not explained = total change minus all attributed cells, so the rows add up to the total. Cells claimed by two changes are shown as shared; a cell that moved against the overall change is never credited. Second estimate: for a conversion-tracking change, measured from the data as the change in the metric if Google Ads conversions had moved like GA4 Google Ads-paid key events (GA4 does not see Ads counting changes); for other changes, only that change's cells put back to period A (same assumption, different arithmetic). Second estimates do not add up. Week B is not split into days before and after each change.
- **[E13]** `ga4_landing_page_metrics` (data) · params `{"client_id": "globex", "traffic_classes": ["google_ads_paid"], "via": "investigate_metric_change"}`
  - Filters: ga4_landing_page; A = 2026-11-23 to 2026-11-29, B = 2026-11-30 to 2026-12-06; traffic_class in [google_ads_paid]; traffic classes: google_ads_paid = source 'google' with medium cpc/ppc/paid; other_paid = other paid mediums (e.g. bing/cpc, paid_social, display); non_paid = organic, (direct)/none, referral, email, social; anything else = unclassified; non_paid is split into channels organic_search (medium organic), direct, email, referral and other_non_paid
  - Source ga4_landing_page.row_id: globex-ga4lp-001009..001012, globex-ga4lp-001033..001036, globex-ga4lp-001057..001060, globex-ga4lp-001081..001084, globex-ga4lp-001105..001108, globex-ga4lp-001129..001132 (+8 more ranges) — 56 IDs
  - Calculation: Sums per group in SQL; conversion_rate = key_event_conversions / sessions; revenue_per_session = purchase_revenue / sessions (Python Decimal).
  <details><summary>Query</summary>

```sql
SELECT "landing_page", sum(sessions) AS sessions, sum(total_users) AS total_users, sum(engaged_sessions) AS engaged_sessions, sum(key_event_conversions) AS key_event_conversions, sum(purchase_revenue) AS purchase_revenue, count(*) AS n_rows, count(DISTINCT date) AS n_days, list(row_id ORDER BY row_id) AS row_ids FROM (SELECT *, session_source || ' / ' || session_medium AS source_medium, CASE WHEN lower(session_source) = 'google' AND lower(session_medium) IN ('cpc','ppc','paid','paidsearch','paid_search') THEN 'google_ads_paid' WHEN lower(session_medium) IN ('cpc', 'ppc', 'paid', 'paidsearch', 'paid_search', 'paid_social', 'paidsocial', 'display', 'cpm', 'cpv', 'cpa', 'banner', 'retargeting') THEN 'other_paid' WHEN lower(session_medium) IN ('organic', 'none', '(none)', 'referral', 'email', 'social', 'organic_social', 'sms', 'push', 'newsletter') THEN 'non_paid' ELSE 'unclassified' END AS traffic_class, CASE WHEN (CASE WHEN lower(session_source) = 'google' AND lower(session_medium) IN ('cpc','ppc','paid','paidsearch','paid_search') THEN 'google_ads_paid' WHEN lower(session_medium) IN ('cpc', 'ppc', 'paid', 'paidsearch', 'paid_search', 'paid_social', 'paidsocial', 'display', 'cpm', 'cpv', 'cpa', 'banner', 'retargeting') THEN 'other_paid' WHEN lower(session_medium) IN ('organic', 'none', '(none)', 'referral', 'email', 'social', 'organic_social', 'sms', 'push', 'newsletter') THEN 'non_paid' ELSE 'unclassified' END) <> 'non_paid' THEN (CASE WHEN lower(session_source) = 'google' AND lower(session_medium) IN ('cpc','ppc','paid','paidsearch','paid_search') THEN 'google_ads_paid' WHEN lower(session_medium) IN ('cpc', 'ppc', 'paid', 'paidsearch', 'paid_search', 'paid_social', 'paidsocial', 'display', 'cpm', 'cpv', 'cpa', 'banner', 'retargeting') THEN 'other_paid' WHEN lower(session_medium) IN ('organic', 'none', '(none)', 'referral', 'email', 'social', 'organic_social', 'sms', 'push', 'newsletter') THEN 'non_paid' ELSE 'unclassified' END) WHEN lower(session_medium) = 'organic' THEN 'organic_search' WHEN lower(session_medium) IN ('none', '(none)') OR lower(session_source) = '(direct)' THEN 'direct' WHEN lower(session_medium) IN ('email', 'newsletter') THEN 'email' WHEN lower(session_medium) = 'referral' THEN 'referral' ELSE 'other_non_paid' END AS channel FROM ga4_landing_page) t WHERE date BETWEEN '2026-11-23' AND '2026-11-29' AND traffic_class IN ('google_ads_paid') GROUP BY "landing_page" ORDER BY "landing_page"
-- +1 more query of the same form (other period / group); all SQL: GET /sessions/tr-globex-01/evidence/E13?client_id=<client>
```
</details>
- **[E8]** `change_event_impact` (data) · params `{"client_id": "globex", "change_event_id": "globex-chg-0009", "via": "investigate_metric_change"}`
  - Filters: ads_campaign_daily; event globex-chg-0009 on 2026-12-01 (2026-12-01 05:40 EST); before = 2026-11-24 to 2026-11-30 (7 days), after = 2026-12-02 to 2026-12-06 (5 days); event day excluded as partial; volumes are per-day averages
  - Source ads_campaign_daily.row_id: globex-adscamp-000345..000350, globex-adscamp-000353..000358, globex-adscamp-000361..000366, globex-adscamp-000369..000374, globex-adscamp-000377..000382, globex-adscamp-000385..000390 (+6 more ranges) — 72 IDs
  - Source ads_change_history.change_event_id: globex-chg-0008..0009 — 2 IDs
  - Calculation: Daily averages for volumes (sum / days); ratios from period sums; % change after vs before; difference between the changed campaign's % change and the control's % change.
  <details><summary>Query</summary>

```sql
SELECT sum(impressions) AS impressions, sum(clicks) AS clicks, sum(cost) AS cost, sum(conversions) AS conversions, sum(conversions_value) AS conversions_value, count(*) AS n_rows, count(DISTINCT date) AS n_days, list(row_id ORDER BY row_id) AS row_ids , sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share END) AS eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_budget_lost_impression_share END) AS budget_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_rank_lost_impression_share END) AS rank_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions END) AS share_impressions FROM ads_campaign_daily WHERE date BETWEEN '2026-11-24' AND '2026-11-30' AND campaign_name = 'Search - Generic'
-- +3 more queries of the same form (other period / group); all SQL: GET /sessions/tr-globex-01/evidence/E8?client_id=<client>
```
</details>
- **[E9]** `change_event_impact` (data) · params `{"client_id": "globex", "change_event_id": "globex-chg-0005", "via": "investigate_metric_change"}`
  - Filters: ads_campaign_daily; event globex-chg-0005 on 2026-11-16 (2026-11-16 08:41 EST); before = 2026-11-09 to 2026-11-15 (7 days), after = 2026-11-17 to 2026-11-23 (7 days); event day excluded as partial; volumes are per-day averages
  - Source ads_campaign_daily.row_id: globex-adscamp-000225..000230, globex-adscamp-000233..000238, globex-adscamp-000241..000246, globex-adscamp-000249..000254, globex-adscamp-000257..000262, globex-adscamp-000265..000270 (+8 more ranges) — 84 IDs
  - Source ads_change_history.change_event_id: globex-chg-0005..0007 — 3 IDs
  - Calculation: Daily averages for volumes (sum / days); ratios from period sums; % change after vs before; difference between the changed campaign's % change and the control's % change.
  <details><summary>Query</summary>

```sql
SELECT sum(impressions) AS impressions, sum(clicks) AS clicks, sum(cost) AS cost, sum(conversions) AS conversions, sum(conversions_value) AS conversions_value, count(*) AS n_rows, count(DISTINCT date) AS n_days, list(row_id ORDER BY row_id) AS row_ids , sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share END) AS eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_budget_lost_impression_share END) AS budget_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_rank_lost_impression_share END) AS rank_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions END) AS share_impressions FROM ads_campaign_daily WHERE date BETWEEN '2026-11-09' AND '2026-11-15' AND campaign_name = 'Search - Generic'
-- +3 more queries of the same form (other period / group); all SQL: GET /sessions/tr-globex-01/evidence/E9?client_id=<client>
```
</details>
- **[E10]** `change_event_impact` (data) · params `{"client_id": "globex", "change_event_id": "globex-chg-0006", "via": "investigate_metric_change"}`
  - Filters: ads_campaign_daily; event globex-chg-0006 on 2026-11-18 (2026-11-18 03:40 EST); before = 2026-11-11 to 2026-11-17 (7 days), after = 2026-11-19 to 2026-11-25 (7 days); event day excluded as partial; volumes are per-day averages
  - Source ads_campaign_daily.row_id: globex-adscamp-000241..000246, globex-adscamp-000249..000254, globex-adscamp-000257..000262, globex-adscamp-000265..000270, globex-adscamp-000273..000278, globex-adscamp-000281..000286 (+8 more ranges) — 84 IDs
  - Source ads_change_history.change_event_id: globex-chg-0005..0007 — 3 IDs
  - Calculation: Daily averages for volumes (sum / days); ratios from period sums; % change after vs before; difference between the changed campaign's % change and the control's % change.
  <details><summary>Query</summary>

```sql
SELECT sum(impressions) AS impressions, sum(clicks) AS clicks, sum(cost) AS cost, sum(conversions) AS conversions, sum(conversions_value) AS conversions_value, count(*) AS n_rows, count(DISTINCT date) AS n_days, list(row_id ORDER BY row_id) AS row_ids , sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share END) AS eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_budget_lost_impression_share END) AS budget_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_rank_lost_impression_share END) AS rank_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions END) AS share_impressions FROM ads_campaign_daily WHERE date BETWEEN '2026-11-11' AND '2026-11-17' AND campaign_name = 'Search - Generic'
-- +3 more queries of the same form (other period / group); all SQL: GET /sessions/tr-globex-01/evidence/E10?client_id=<client>
```
</details>
- **[E11]** `change_event_impact` (data) · params `{"client_id": "globex", "change_event_id": "globex-chg-0007", "via": "investigate_metric_change"}`
  - Filters: ads_campaign_daily; event globex-chg-0007 on 2026-11-20 (2026-11-20 08:40 EST); before = 2026-11-13 to 2026-11-19 (7 days), after = 2026-11-21 to 2026-11-27 (7 days); event day excluded as partial; volumes are per-day averages
  - Source ads_campaign_daily.row_id: globex-adscamp-000257..000262, globex-adscamp-000265..000270, globex-adscamp-000273..000278, globex-adscamp-000281..000286, globex-adscamp-000289..000294, globex-adscamp-000297..000302 (+8 more ranges) — 84 IDs
  - Source ads_change_history.change_event_id: globex-chg-0005..0007 — 3 IDs
  - Calculation: Daily averages for volumes (sum / days); ratios from period sums; % change after vs before; difference between the changed campaign's % change and the control's % change.
  <details><summary>Query</summary>

```sql
SELECT sum(impressions) AS impressions, sum(clicks) AS clicks, sum(cost) AS cost, sum(conversions) AS conversions, sum(conversions_value) AS conversions_value, count(*) AS n_rows, count(DISTINCT date) AS n_days, list(row_id ORDER BY row_id) AS row_ids , sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share END) AS eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_budget_lost_impression_share END) AS budget_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_rank_lost_impression_share END) AS rank_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions END) AS share_impressions FROM ads_campaign_daily WHERE date BETWEEN '2026-11-13' AND '2026-11-19' AND campaign_name = 'Search - Generic'
-- +3 more queries of the same form (other period / group); all SQL: GET /sessions/tr-globex-01/evidence/E11?client_id=<client>
```
</details>
- **[E3]** `decompose_metric_change` (data) · params `{"client_id": "globex", "metric": "cost_per_conversion", "campaign_type": "SEARCH", "via": "investigate_metric_change", "segment_by": "device"}`
  - Filters: ads_campaign_daily; A = 2026-11-23 to 2026-11-29, B = 2026-11-30 to 2026-12-06; segment_by = device; campaign_type = SEARCH
  - Source ads_campaign_daily.row_id: globex-adscamp-000337..000342, globex-adscamp-000345..000350, globex-adscamp-000353..000358, globex-adscamp-000361..000366, globex-adscamp-000369..000374, globex-adscamp-000377..000382 (+8 more ranges) — 84 IDs
  - Calculation: cost_per_conversion = sum(cost) / sum(conversions). Contribution of segment s = dcost_s x (1/conversions_A + 1/conversions_B)/2 - dconversions_s x (cost_A + cost_B) / (2 x conversions_A x conversions_B), times 1. This is an exact identity: contributions sum to the total change; only display rounding remains. Factor split per segment (midpoint weights, also exact): cost = clicks x CPC and conversions = clicks x conversion rate, giving click-volume, CPC and conversion-rate effects.
  <details><summary>Query</summary>

```sql
SELECT "device", sum(impressions) AS impressions, sum(clicks) AS clicks, sum(cost) AS cost, sum(conversions) AS conversions, sum(conversions_value) AS conversions_value, count(*) AS n_rows, count(DISTINCT date) AS n_days, list(row_id ORDER BY row_id) AS row_ids , sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share END) AS eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_budget_lost_impression_share END) AS budget_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_rank_lost_impression_share END) AS rank_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions END) AS share_impressions FROM ads_campaign_daily WHERE date BETWEEN '2026-11-23' AND '2026-11-29' AND upper(campaign_type) = upper('SEARCH') GROUP BY "device" ORDER BY "device"
-- +1 more query of the same form (other period / group); all SQL: GET /sessions/tr-globex-01/evidence/E3?client_id=<client>
```
</details>
- **[E6]** `ads_change_history` (data) · params `{"client_id": "globex", "via": "investigate_metric_change"}`
  - Filters: ads_change_history; local dates 2026-11-16 to 2026-12-06 (America/New_York): the two periods plus one week before
  - Source ads_change_history.change_event_id: globex-chg-0005..0009 — 5 IDs
  - Calculation: Category, campaign mapping, local time and weekday derived in Python; user emails withheld.
  <details><summary>Query</summary>

```sql
SELECT * FROM ads_change_history ORDER BY timestamp_utc, change_event_id
```
</details>
- **[E7]** `change_event_impact` (data) · params `{"client_id": "globex", "change_event_id": "globex-chg-0008", "via": "investigate_metric_change"}`
  - Filters: ads_campaign_daily; event globex-chg-0008 on 2026-12-01 (2026-12-01 03:12 EST); before = 2026-11-24 to 2026-11-30 (7 days), after = 2026-12-02 to 2026-12-06 (5 days); event day excluded as partial; volumes are per-day averages
  - Source ads_campaign_daily.row_id: globex-adscamp-000345..000400, globex-adscamp-000409..000448 — 96 IDs
  - Source ads_change_history.change_event_id: globex-chg-0008..0009 — 2 IDs
  - Calculation: Daily averages for volumes (sum / days); ratios from period sums; % change after vs before; difference between the changed campaign's % change and the control's % change.
  - Note: globex-chg-0008 is not tied to one campaign (account-wide (conversion tracking)); there is no unaffected control group, so before/after differences cannot be attributed to it alone.
  <details><summary>Query</summary>

```sql
SELECT sum(impressions) AS impressions, sum(clicks) AS clicks, sum(cost) AS cost, sum(conversions) AS conversions, sum(conversions_value) AS conversions_value, count(*) AS n_rows, count(DISTINCT date) AS n_days, list(row_id ORDER BY row_id) AS row_ids , sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share END) AS eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_budget_lost_impression_share END) AS budget_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_rank_lost_impression_share END) AS rank_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions END) AS share_impressions FROM ads_campaign_daily WHERE date BETWEEN '2026-11-24' AND '2026-11-30'
-- +1 more query of the same form (other period / group); all SQL: GET /sessions/tr-globex-01/evidence/E7?client_id=<client>
```
</details>

**Figures used** (each computed by the tool named in its evidence record)

| Figure | Value | What it is | Evidence |
|---|---|---|---|
| F117 | $46.87 | cost_per_conversion · total · A 2026-11-23..2026-11-29 | E2 |
| F118 | $63.77 | cost_per_conversion · total · B 2026-11-30..2026-12-06 | E2 |
| F119 | +$16.90 | cost_per_conversion · total change A→B | E2 |
| F120 | +36.1% | cost_per_conversion · total % change A→B | E2 |
| F4 | -0.5% | TOTAL (filtered) · cost · % change | E1 |
| F16 | -0.6% | TOTAL (filtered) · clicks · % change | E1 |
| F8 | -26.9% | TOTAL (filtered) · conversions · % change | E1 |
| F270 | $46.87 | cost_per_conversion · lowest week before latest | E5 |
| F271 | $49.92 | cost_per_conversion · highest week before latest | E5 |
| F273 | +31.1% | cost_per_conversion · latest week vs mean of earlier weeks (% change) | E5 |
| F266 | $46.87 | cost_per_conversion · week 2026-11-23..2026-11-29 | E5 |
| F17 | $2.15 | TOTAL (filtered) · cpc · A | E1 |
| F18 | $2.15 | TOTAL (filtered) · cpc · B | E1 |
| F21 | 4.6% | TOTAL (filtered) · conversion_rate · A | E1 |
| F22 | 3.4% | TOTAL (filtered) · conversion_rate · B | E1 |
| F121 | +$12.52 | Search - Brand · contribution to cost_per_conversion change | E2 |
| F122 | 74.1% | Search - Brand · share of cost_per_conversion change | E2 |
| F127 | +$3.24 | Search - Generic · contribution to cost_per_conversion change | E2 |
| F128 | 19.2% | Search - Generic · share of cost_per_conversion change | E2 |
| F133 | +$1.14 | Search - Services · contribution to cost_per_conversion change | E2 |
| F134 | 6.7% | Search - Services · share of cost_per_conversion change | E2 |
| F143 | +$12.43 | Search - Brand · conversion-rate effect on cost_per_conversion | E2 |
| F147 | +$3.82 | Search - Generic · conversion-rate effect on cost_per_conversion | E2 |
| F615 | 1.08 | Ads / GA4 ratio · 2026-11-23 | E12 |
| F633 | 1.09 | Ads / GA4 ratio · 2026-11-29 | E12 |
| F639 | 0.92 | Ads / GA4 ratio · 2026-12-01 | E12 |
| F654 | 0.95 | Ads / GA4 ratio · 2026-12-06 | E12 |
| F577 | -26.8% | Google Ads · all campaigns · conversions · % change | E12 |
| F585 | -18.6% | GA4 · google_ads_paid (google / cpc) · key_event_conversions · % change | E12 |
| F610 | -8.2 pp | Ads conversions % change minus GA4 google_ads_paid key events % change | E12 |
| F728 | +$13.26 | globex-chg-0008 (tracking, Purchase (Trial Start)) · contribution to the change (attribute_causes) | E14 |
| F729 | 78% | globex-chg-0008 (tracking, Purchase (Trial Start)) · share of the change (attribute_causes) | E14 |
| F727 | 38% | globex-chg-0008 (tracking, Purchase (Trial Start)) · share of the change if Ads conversions had moved like GA4 | E14 |
| F732 | +$3.82 | Shared by globex-chg-0008 + globex-chg-0009 (cannot be split) · contribution to the change (attribute_causes) | E14 |
| F733 | 23% | Shared by globex-chg-0008 + globex-chg-0009 (cannot be split) · share of the change (attribute_causes) | E14 |
| F731 | 28% | Shared by globex-chg-0008 + globex-chg-0009 (cannot be split) · share of the change if only it is undone | E14 |
| F734 | -$0.17 | not explained by any listed change · contribution | E14 |
| F713 | -85.2% | /pricing · sessions · % change | E13 |
| F722 | 4.1% | GA4 paid conversion rate · /pricing + /pricing-v2 · A | E13 |
| F723 | 2.3% | GA4 paid conversion rate · /pricing + /pricing-v2 · B | E13 |
| F724 | 4.1% | GA4 paid conversion rate · other pages · A | E13 |
| F725 | 4.0% | GA4 paid conversion rate · other pages · B | E13 |
| F721 | 82.7% | GA4 paid key events · share of the change on /pricing + /pricing-v2 | E13 |
| F365 | -2.2 pp | globex-chg-0009 · cost_per_conversion · changed campaign minus control | E8 |
| F387 | +3.6% | Search - Generic (changed campaign) · cost_per_conversion · % change | E9 |
| F455 | +0.7% | Search - Generic (changed campaign) · cost_per_conversion · % change | E10 |
| F523 | -1.3% | Search - Generic (changed campaign) · cost_per_conversion · % change | E11 |
| F142 | +$0.12 | Search - Brand · CPC effect on cost_per_conversion | E2 |
| F648 | 0.90 | Ads / GA4 ratio · 2026-12-04 | E12 |
| F20 | +0.2% | TOTAL (filtered) · cpc · % change | E1 |
| F29 | 0.0 pp | TOTAL (filtered) · search_budget_lost_impression_share · change (pp) | E1 |
| F9 | $46.87 | TOTAL (filtered) · cost_per_conversion · A | E1 |
| F10 | $63.77 | TOTAL (filtered) · cost_per_conversion · B | E1 |


_Verification: 53 figures and 13 citations checked against tool output; every figure above was printed from a tool result. The verifier rejected 1 earlier draft(s): findings[3]: figures typed without a tool behind them: '38%' (in "… So the share is roughly 38% to 78%. [E14]…"), '78%' (in "… share is roughly 38% to 78%. [E14]…"). Replace each with the [[F#]] handle of a tool result (change values have handles too), or call a tool to compute it. Write small counts and durations in words. | findings[4]: [[F713]] is '/pricing · sessions · % change' (-85.2%), not a number of sessions; cite the handle for that figure. | causes[0].contribution: figures typed without a tool behind them: '38%' (in "…at as a range of roughly 38% to 78%. Approx…"), '78%' (in "… range of roughly 38% to 78%. Approximate.…"). Replace each with the [[F#]] handle of a tool result (change values have handles too), or call a tool to compute it. Write small counts and durations in words._


---

## Turn 2 (completed, model claude-sonnet-5-5, 1 LLM calls, $0.0285)

**Account manager:** Was it the bidding change on Tuesday?

**Agent progress (streamed):**

- _Working on it (model claude-sonnet-5-5; 9 earlier messages in context)._
- _Thinking (model step 1)…_
- verification attempt 1: **passed** (21 figures, 8 citations)

**Agent answer:**

## No. The change history shows no bidding change on Tuesday 1 December, or anywhere in the week of the rise. The two edits made that Tuesday were a conversion-counting change (globex-chg-0008) and a Generic ad final-URL change (globex-chg-0009).

_Client: Globex Software (globex) · Google Ads 987-654-3210 · GA4 properties/520002 · currency USD_

The change history from 16 Nov to 6 Dec lists five events. The three bidding edits were all on Search - Generic and all before the comparison week: a CPC bid change on Monday 16 Nov (globex-chg-0005, **$0.80** to **$0.85**), another on Wednesday 18 Nov (globex-chg-0006, **$0.80** to **$0.85**) and a target CPA change on Friday 20 Nov (globex-chg-0007, **$45.00** to **$42.00**). Nothing bidding-related was recorded on or after 30 Nov. [E6]

The bidding edits do not match the rise. In their own seven-day windows, Generic cost per conversion moved by **+3.6%**, **+0.7%** and **-1.3%**, and the other Search campaigns moved in a similar way. The week before the jump was the lowest of the seven weeks (**$46.87**), after those edits. [E9][E10][E11][E5] _(E9: before 2026-11-09 to 2026-11-15 vs after 2026-11-17 to 2026-11-23 (around globex-chg-0005); E10: before 2026-11-11 to 2026-11-17 vs after 2026-11-19 to 2026-11-25 (around globex-chg-0006); E11: before 2026-11-13 to 2026-11-19 vs after 2026-11-21 to 2026-11-27 (around globex-chg-0007); E5: complete weeks 2026-10-12 to 2026-12-06)_

CPC was flat in the week of the rise (**$2.15** to **$2.15**) and clicks were flat (**-0.6%**). Bid-driven changes would show up in click cost or volume. The rise came from conversion rate falling (**4.6%** to **3.4%**), which fits the Tuesday tracking and landing-page changes, not bids. Those two overlap, so the data cannot separate them (see the earlier answer). [E1][E2][E14]

- **Ruled out — Bidding changes on Search - Generic (globex-chg-0005, -0006, -0007):** No bidding change was recorded on Tuesday 1 Dec or in the week of the rise. The three recorded edits were 16, 18 and 20 Nov. Their before/after windows show only small shifts (**+3.6%**, **+0.7%**, **-1.3%**). CPC did not move in the affected week (**+0.2%**). [E6] [E9][E10][E11][E1] _(E9: before 2026-11-09 to 2026-11-15 vs after 2026-11-17 to 2026-11-23 (around globex-chg-0005); E10: before 2026-11-11 to 2026-11-17 vs after 2026-11-19 to 2026-11-25 (around globex-chg-0006); E11: before 2026-11-13 to 2026-11-19 vs after 2026-11-21 to 2026-11-27 (around globex-chg-0007))_
- **Cannot be determined — Tuesday 1 Dec conversion-counting change (globex-chg-0008) and Generic final-URL change (globex-chg-0009):** These are the only two edits on Tuesday. Together they account for most of the rise, but they overlap and one is a tracking change, so the data cannot separate them. See the earlier answer for the shares. [E14]

### Gaps, assumptions and data-quality flags

- This relies on the change history already pulled for 16 Nov to 6 Dec. It only records edits logged in Google Ads. Bidding changes made outside the account (for example by a script or rule not logged here) would not appear. [E6]
- Change history has a possible missing or duplicate event around globex-chg-0006, so the old-to-new values of the earlier bid edits may not be reliable. [E6]
- If you mean a particular Tuesday change we haven't looked at, send me the detail and I'll check it.
- `TRACKING_CHANGE_IN_WINDOW` (high, raised by code in [E6]): globex-chg-0008 changed conversion tracking (COUNTING_TYPE: MANY_PER_CLICK → ONE_PER_CLICK) on 2026-12-01 03:12 EST, within the two compared periods (A or B). Reported Ads conversions before and after are not like-for-like.
- `OVERLAPPING_CHANGES` (high, raised by code in [E9]): Other changes in the same window may confound globex-chg-0005: globex-chg-0006 (bidding, Search - Generic, 2026-11-18 03:40 EST); globex-chg-0007 (bidding, Search - Generic, 2026-11-20 08:40 EST)
- `OVERLAPPING_CHANGES` (high, raised by code in [E10]): Other changes in the same window may confound globex-chg-0006: globex-chg-0005 (bidding, Search - Generic, 2026-11-16 08:41 EST); globex-chg-0007 (bidding, Search - Generic, 2026-11-20 08:40 EST)
- `OVERLAPPING_CHANGES` (high, raised by code in [E11]): Other changes in the same window may confound globex-chg-0007: globex-chg-0005 (bidding, Search - Generic, 2026-11-16 08:41 EST); globex-chg-0006 (bidding, Search - Generic, 2026-11-18 03:40 EST)

_Comparison periods: current period B = 2026-11-30 to 2026-12-06, compared with A = 2026-11-23 to 2026-11-29._

### Sources

- **[E6]** `ads_change_history` (data) · params `{"client_id": "globex", "via": "investigate_metric_change"}`
  - Filters: ads_change_history; local dates 2026-11-16 to 2026-12-06 (America/New_York): the two periods plus one week before
  - Source ads_change_history.change_event_id: globex-chg-0005..0009 — 5 IDs
  - Calculation: Category, campaign mapping, local time and weekday derived in Python; user emails withheld.
  <details><summary>Query</summary>

```sql
SELECT * FROM ads_change_history ORDER BY timestamp_utc, change_event_id
```
</details>
- **[E9]** `change_event_impact` (data) · params `{"client_id": "globex", "change_event_id": "globex-chg-0005", "via": "investigate_metric_change"}`
  - Filters: ads_campaign_daily; event globex-chg-0005 on 2026-11-16 (2026-11-16 08:41 EST); before = 2026-11-09 to 2026-11-15 (7 days), after = 2026-11-17 to 2026-11-23 (7 days); event day excluded as partial; volumes are per-day averages
  - Source ads_campaign_daily.row_id: globex-adscamp-000225..000230, globex-adscamp-000233..000238, globex-adscamp-000241..000246, globex-adscamp-000249..000254, globex-adscamp-000257..000262, globex-adscamp-000265..000270 (+8 more ranges) — 84 IDs
  - Source ads_change_history.change_event_id: globex-chg-0005..0007 — 3 IDs
  - Calculation: Daily averages for volumes (sum / days); ratios from period sums; % change after vs before; difference between the changed campaign's % change and the control's % change.
  <details><summary>Query</summary>

```sql
SELECT sum(impressions) AS impressions, sum(clicks) AS clicks, sum(cost) AS cost, sum(conversions) AS conversions, sum(conversions_value) AS conversions_value, count(*) AS n_rows, count(DISTINCT date) AS n_days, list(row_id ORDER BY row_id) AS row_ids , sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share END) AS eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_budget_lost_impression_share END) AS budget_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_rank_lost_impression_share END) AS rank_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions END) AS share_impressions FROM ads_campaign_daily WHERE date BETWEEN '2026-11-09' AND '2026-11-15' AND campaign_name = 'Search - Generic'
-- +3 more queries of the same form (other period / group); all SQL: GET /sessions/tr-globex-01/evidence/E9?client_id=<client>
```
</details>
- **[E10]** `change_event_impact` (data) · params `{"client_id": "globex", "change_event_id": "globex-chg-0006", "via": "investigate_metric_change"}`
  - Filters: ads_campaign_daily; event globex-chg-0006 on 2026-11-18 (2026-11-18 03:40 EST); before = 2026-11-11 to 2026-11-17 (7 days), after = 2026-11-19 to 2026-11-25 (7 days); event day excluded as partial; volumes are per-day averages
  - Source ads_campaign_daily.row_id: globex-adscamp-000241..000246, globex-adscamp-000249..000254, globex-adscamp-000257..000262, globex-adscamp-000265..000270, globex-adscamp-000273..000278, globex-adscamp-000281..000286 (+8 more ranges) — 84 IDs
  - Source ads_change_history.change_event_id: globex-chg-0005..0007 — 3 IDs
  - Calculation: Daily averages for volumes (sum / days); ratios from period sums; % change after vs before; difference between the changed campaign's % change and the control's % change.
  <details><summary>Query</summary>

```sql
SELECT sum(impressions) AS impressions, sum(clicks) AS clicks, sum(cost) AS cost, sum(conversions) AS conversions, sum(conversions_value) AS conversions_value, count(*) AS n_rows, count(DISTINCT date) AS n_days, list(row_id ORDER BY row_id) AS row_ids , sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share END) AS eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_budget_lost_impression_share END) AS budget_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_rank_lost_impression_share END) AS rank_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions END) AS share_impressions FROM ads_campaign_daily WHERE date BETWEEN '2026-11-11' AND '2026-11-17' AND campaign_name = 'Search - Generic'
-- +3 more queries of the same form (other period / group); all SQL: GET /sessions/tr-globex-01/evidence/E10?client_id=<client>
```
</details>
- **[E11]** `change_event_impact` (data) · params `{"client_id": "globex", "change_event_id": "globex-chg-0007", "via": "investigate_metric_change"}`
  - Filters: ads_campaign_daily; event globex-chg-0007 on 2026-11-20 (2026-11-20 08:40 EST); before = 2026-11-13 to 2026-11-19 (7 days), after = 2026-11-21 to 2026-11-27 (7 days); event day excluded as partial; volumes are per-day averages
  - Source ads_campaign_daily.row_id: globex-adscamp-000257..000262, globex-adscamp-000265..000270, globex-adscamp-000273..000278, globex-adscamp-000281..000286, globex-adscamp-000289..000294, globex-adscamp-000297..000302 (+8 more ranges) — 84 IDs
  - Source ads_change_history.change_event_id: globex-chg-0005..0007 — 3 IDs
  - Calculation: Daily averages for volumes (sum / days); ratios from period sums; % change after vs before; difference between the changed campaign's % change and the control's % change.
  <details><summary>Query</summary>

```sql
SELECT sum(impressions) AS impressions, sum(clicks) AS clicks, sum(cost) AS cost, sum(conversions) AS conversions, sum(conversions_value) AS conversions_value, count(*) AS n_rows, count(DISTINCT date) AS n_days, list(row_id ORDER BY row_id) AS row_ids , sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share END) AS eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_budget_lost_impression_share END) AS budget_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_rank_lost_impression_share END) AS rank_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions END) AS share_impressions FROM ads_campaign_daily WHERE date BETWEEN '2026-11-13' AND '2026-11-19' AND campaign_name = 'Search - Generic'
-- +3 more queries of the same form (other period / group); all SQL: GET /sessions/tr-globex-01/evidence/E11?client_id=<client>
```
</details>
- **[E5]** `weekly_trend` (data) · params `{"client_id": "globex", "metric": "cost_per_conversion", "campaign_type": "SEARCH", "via": "investigate_metric_change"}`
  - Filters: ads_campaign_daily; complete Mon-Sun weeks 2026-10-12 to 2026-12-06; campaign_type = SEARCH
  - Source ads_campaign_daily.row_id: globex-adscamp-000001..000006, globex-adscamp-000009..000014, globex-adscamp-000017..000022, globex-adscamp-000025..000030, globex-adscamp-000033..000038, globex-adscamp-000041..000046 (+50 more ranges) — 336 IDs
  - Calculation: cost_per_conversion per complete week from weekly sums; week-over-week % changes; range of the weeks before the latest week.
  <details><summary>Query</summary>

```sql
SELECT sum(impressions) AS impressions, sum(clicks) AS clicks, sum(cost) AS cost, sum(conversions) AS conversions, sum(conversions_value) AS conversions_value, count(*) AS n_rows, count(DISTINCT date) AS n_days, list(row_id ORDER BY row_id) AS row_ids , sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share END) AS eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_budget_lost_impression_share END) AS budget_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_rank_lost_impression_share END) AS rank_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions END) AS share_impressions FROM ads_campaign_daily WHERE date BETWEEN '2026-10-12' AND '2026-10-18' AND upper(campaign_type) = upper('SEARCH')
-- +1 more query of the same form (other period / group); all SQL: GET /sessions/tr-globex-01/evidence/E5?client_id=<client>
```
</details>
- **[E1]** `ads_campaign_metrics` (data) · params `{"client_id": "globex", "group_by": "campaign", "campaign_type": "SEARCH", "via": "investigate_metric_change"}`
  - Filters: ads_campaign_daily; A = 2026-11-23 to 2026-11-29, B = 2026-11-30 to 2026-12-06; campaign_type = SEARCH
  - Source ads_campaign_daily.row_id: globex-adscamp-000337..000342, globex-adscamp-000345..000350, globex-adscamp-000353..000358, globex-adscamp-000361..000366, globex-adscamp-000369..000374, globex-adscamp-000377..000382 (+8 more ranges) — 84 IDs
  - Calculation: Sums per group and period in SQL; ratios computed in Python Decimal from the sums (cost/conversions, cost/clicks, conversions/clicks, clicks/impressions); impression share = impressions / eligible impressions.
  <details><summary>Query</summary>

```sql
SELECT "campaign_name", sum(impressions) AS impressions, sum(clicks) AS clicks, sum(cost) AS cost, sum(conversions) AS conversions, sum(conversions_value) AS conversions_value, count(*) AS n_rows, count(DISTINCT date) AS n_days, list(row_id ORDER BY row_id) AS row_ids , sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share END) AS eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_budget_lost_impression_share END) AS budget_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_rank_lost_impression_share END) AS rank_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions END) AS share_impressions FROM ads_campaign_daily WHERE date BETWEEN '2026-11-23' AND '2026-11-29' AND upper(campaign_type) = upper('SEARCH') GROUP BY "campaign_name" ORDER BY "campaign_name"
-- +1 more query of the same form (other period / group); all SQL: GET /sessions/tr-globex-01/evidence/E1?client_id=<client>
```
</details>
- **[E2]** `decompose_metric_change` (data) · params `{"client_id": "globex", "metric": "cost_per_conversion", "campaign_type": "SEARCH", "via": "investigate_metric_change", "segment_by": "campaign"}`
  - Filters: ads_campaign_daily; A = 2026-11-23 to 2026-11-29, B = 2026-11-30 to 2026-12-06; segment_by = campaign; campaign_type = SEARCH
  - Source ads_campaign_daily.row_id: globex-adscamp-000337..000342, globex-adscamp-000345..000350, globex-adscamp-000353..000358, globex-adscamp-000361..000366, globex-adscamp-000369..000374, globex-adscamp-000377..000382 (+8 more ranges) — 84 IDs
  - Calculation: cost_per_conversion = sum(cost) / sum(conversions). Contribution of segment s = dcost_s x (1/conversions_A + 1/conversions_B)/2 - dconversions_s x (cost_A + cost_B) / (2 x conversions_A x conversions_B), times 1. This is an exact identity: contributions sum to the total change; only display rounding remains. Factor split per segment (midpoint weights, also exact): cost = clicks x CPC and conversions = clicks x conversion rate, giving click-volume, CPC and conversion-rate effects.
  <details><summary>Query</summary>

```sql
SELECT "campaign_name", sum(impressions) AS impressions, sum(clicks) AS clicks, sum(cost) AS cost, sum(conversions) AS conversions, sum(conversions_value) AS conversions_value, count(*) AS n_rows, count(DISTINCT date) AS n_days, list(row_id ORDER BY row_id) AS row_ids , sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share END) AS eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_budget_lost_impression_share END) AS budget_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_rank_lost_impression_share END) AS rank_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions END) AS share_impressions FROM ads_campaign_daily WHERE date BETWEEN '2026-11-23' AND '2026-11-29' AND upper(campaign_type) = upper('SEARCH') GROUP BY "campaign_name" ORDER BY "campaign_name"
-- +1 more query of the same form (other period / group); all SQL: GET /sessions/tr-globex-01/evidence/E2?client_id=<client>
```
</details>
- **[E14]** `attribute_causes` (data) · params `{"client_id": "globex", "decomposition_evidence_id": "E2", "change_event_ids": ["globex-chg-0008", "globex-chg-0009"]}`
  - Filters: cells of E2 (ads_campaign_daily; A = 2026-11-23 to 2026-11-29, B = 2026-11-30 to 2026-12-06; segment_by = campaign; campaign_type = SEARCH)
  - Source ads_campaign_daily.row_id: globex-adscamp-000337..000342, globex-adscamp-000345..000350, globex-adscamp-000353..000358, globex-adscamp-000361..000366, globex-adscamp-000369..000374, globex-adscamp-000377..000382 (+8 more ranges) — 84 IDs
  - Calculation: ASSUMPTION: each kind of change acts through fixed parts of its campaign's contribution (bidding: click volume, CPC, conversion rate; budget: click volume; keyword: click volume; status: click volume, CPC, conversion rate; landing_page: conversion rate; ad: conversion rate; tracking: conversion rate; uncategorised: click volume, CPC, conversion rate; tracking on every campaign). Under that assumption, contribution = sum of those cells of the exact midpoint split, and not explained = total change minus all attributed cells, so the rows add up to the total. Cells claimed by two changes are shown as shared; a cell that moved against the overall change is never credited. Second estimate: for a conversion-tracking change, measured from the data as the change in the metric if Google Ads conversions had moved like GA4 Google Ads-paid key events (GA4 does not see Ads counting changes); for other changes, only that change's cells put back to period A (same assumption, different arithmetic). Second estimates do not add up. Week B is not split into days before and after each change.

**Figures used** (each computed by the tool named in its evidence record)

| Figure | Value | What it is | Evidence |
|---|---|---|---|
| F275 | $0.80 | globex-chg-0005 · CPC_BID · old value | E6 |
| F276 | $0.85 | globex-chg-0005 · CPC_BID · new value | E6 |
| F277 | $0.80 | globex-chg-0006 · CPC_BID · old value | E6 |
| F278 | $0.85 | globex-chg-0006 · CPC_BID · new value | E6 |
| F279 | $45.00 | globex-chg-0007 · BIDDING_STRATEGY_TARGET · old value | E6 |
| F280 | $42.00 | globex-chg-0007 · BIDDING_STRATEGY_TARGET · new value | E6 |
| F387 | +3.6% | Search - Generic (changed campaign) · cost_per_conversion · % change | E9 |
| F455 | +0.7% | Search - Generic (changed campaign) · cost_per_conversion · % change | E10 |
| F523 | -1.3% | Search - Generic (changed campaign) · cost_per_conversion · % change | E11 |
| F266 | $46.87 | cost_per_conversion · week 2026-11-23..2026-11-29 | E5 |
| F17 | $2.15 | TOTAL (filtered) · cpc · A | E1 |
| F18 | $2.15 | TOTAL (filtered) · cpc · B | E1 |
| F16 | -0.6% | TOTAL (filtered) · clicks · % change | E1 |
| F21 | 4.6% | TOTAL (filtered) · conversion_rate · A | E1 |
| F22 | 3.4% | TOTAL (filtered) · conversion_rate · B | E1 |
| F20 | +0.2% | TOTAL (filtered) · cpc · % change | E1 |


_Verification: 21 figures and 8 citations checked against tool output; every figure above was printed from a tool result._

