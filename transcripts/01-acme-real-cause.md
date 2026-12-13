# Transcript — session `tr-acme-01` (client `acme`)

_Created 2026-12-12T23:41:14+00:00_


---

## Turn 1 (completed, model claude-sonnet-5-5, 3 LLM calls, $0.1322)

**Account manager:** Cost per conversion on the Search campaigns rose sharply last week. What happened, and what should we tell the client?

**Agent progress (streamed):**

- _Working on it (model claude-sonnet-5-5; 0 earlier messages in context)._
- _Thinking (model step 1)…_
- tool call `investigate_metric_change` `{"client_id": "acme", "metric": "cost_per_conversion"}`
- _investigate: 1_campaign_metrics_
- _investigate: 2_decompose_by_campaign_
- _investigate: 3_decompose_by_device_
- _investigate: 4_decompose_by_keyword_
- _investigate: 5_weekly_trend_
- _investigate: 6_change_history_
- _investigate: 7_impact_acme-chg-0010_
- _investigate: 7_impact_acme-chg-0011_
- _investigate: 7_impact_acme-chg-0012_
- _investigate: 7_impact_acme-chg-0009_
- _investigate: 7_impact_acme-chg-0008_
- _investigate: 8_ads_vs_ga4_
- _investigate: 9_ga4_paid_landing_pages_
  - result: evidence E1, E2, E3, E4, E5, E6, E7, E8, E9, E10, E11, E12, E13; 5 flag(s)
- _Thinking (model step 2)…_
- tool call `attribute_causes` `{"client_id": "acme", "decomposition_evidence_id": "E2", "change_event_ids": ["acme-chg-0010", "acme-chg-0011", "acme-chg-0012"]}`
  - result: evidence E14
- _Thinking (model step 3)…_
- verification attempt 1: **passed** (56 figures, 12 citations)

**Agent answer:**

## Search cost per conversion rose from **$12.94** to **$17.79** (**+37.4%**), well outside normal weekly movement. Two changes made that week explain most of it: the Search - Generic bidding switch and the Search - Brand budget cut. [E1]

_Client: Acme Outdoor Co (acme) · Google Ads 123-456-7890 · GA4 properties/410001 · currency USD_

The rise is real. The seven earlier weeks ran between **$12.94** and **$13.88**, with a mean of **$13.38**. Last week was **+33.0%** above that mean, and the largest earlier week-over-week move was **6.8%**. The comparison week was the lowest of the period, so the week-over-week figure is slightly exaggerated, but the rise holds against the mean too [E5]. _(E5: complete weeks 2026-10-12 to 2026-12-06)_

By campaign (2026-11-30 to 2026-12-06 vs 2026-11-23 to 2026-11-29), Search - Generic contributed **+$2.60** (**53.7%** of the change) and Search - Brand **+$2.16** (**44.5%**). Competitor contributed only **+$0.09**. In Generic, cost per conversion went from **$36.23** to **$54.44**. CPC rose **+18.0%** and conversion rate fell from **3.3%** to **2.6%** [E1][E2].

Search - Generic bidding changed (acme-chg-0010, Tuesday 2026-12-01) from TARGET_CPA (target 30.00) to MAXIMIZE_CLICKS. In the 2026-11-24 to 2026-11-30 window vs 2026-12-02 to 2026-12-06, Generic cost per conversion went from **$35.77** to **$60.96**, CPC from **$1.20** to **$1.48** and daily conversions from **13.25** to **9.82**. Generic's cost per conversion rose **+50.6 pp** more than the control's. This is the pattern you would expect when the campaign stops optimising to a CPA target [E7]. The control group includes Brand, which was being cut at the same time, so the control is imperfect. _(E7: before 2026-11-24 to 2026-11-30 vs after 2026-12-02 to 2026-12-06 (around acme-chg-0010))_

Search - Brand's daily budget was cut (acme-chg-0011, Wednesday 2026-12-02) from **$300.00** to **$220.00**. Between 2026-11-25 to 2026-12-01 and 2026-12-03 to 2026-12-06, Brand's budget-lost impression share went from **3.0%** to **25.1%** and clicks per day fell **-29.0%**. Brand's own cost per conversion barely moved, from **$4.79** to **$5.11**. The blended figure rose because Brand supplies a large share of the cheapest conversions, and fewer of them are now being bought [E8][E2]. The control for this comparison includes Generic, which was also affected by the bidding change. [E6] _(E8: before 2026-11-25 to 2026-12-01 vs after 2026-12-03 to 2026-12-06 (around acme-chg-0011))_

Attribution of the **+$4.84** change (approximate, by cause): the bidding change accounts for **+$2.39** (**49%**), with a second estimate of **56%**. The Brand budget cut accounts for **+$1.44** (**30%**), with a second estimate of **35%**. **+$0.21** (**4%**) is shared between the bidding change and the negative keyword and cannot be split. **+$0.81** (**17%**) is not explained by any listed change [E14]. [E2]

Ads and GA4 agree on direction. Google Ads conversions fell **-19.3%** and GA4 google / cpc key events fell **-18.7%**. The Ads-to-GA4 ratio stayed in a narrow range day to day, so conversion counting does not look like the cause [E12]. GA4 paid conversion rate dropped from **5.5%** to **4.6%** on every landing page by a similar amount, so no single page is at fault [E13]. Non-paid GA4 events fell mainly because of email (**-53.9%**). Organic search, the demand proxy, rose **+5.3%**, so there is no sign of a demand drop [E12].

### Suspected causes

| Suspected cause | Label | Contribution | Evidence |
|---|---|---|---|
| acme-chg-0010: Search - Generic bidding changed from TARGET_CPA to MAXIMIZE_CLICKS | **Supported** | About **+$2.39**, roughly **49%** of the **+$4.84** change (2026-11-30 to 2026-12-06 vs 2026-11-23 to 2026-11-29). Second estimate (undoing only this change): **56%**. | E7, E14, E2 |
| acme-chg-0011: Search - Brand daily budget cut | **Supported** | About **+$1.44**, roughly **30%** of the change. Second estimate: **35%**. | E8, E10, E14, E2 |
| acme-chg-0012: negative keyword 'free' (broad) added to Search - Generic | **Cannot be determined** | Shared with the bidding change: **+$0.21** (**4%**), which cannot be split between the two. | E9, E14 |
| acme-chg-0009 and acme-chg-0008: Brand ad copy changes | **Ruled out** | No meaningful contribution. | E10, E11 |
| acme-chg-0002: attribution model change to DATA_DRIVEN (2026-10-20) | **Ruled out** | No contribution to the week-over-week change. | E5, E6, E12 |
| Unexplained remainder / other factors | **Cannot be determined** | **+$0.81** (**17%**) is not explained. | E2, E14 |

- **Supported — acme-chg-0010: Search - Generic bidding changed from TARGET_CPA to MAXIMIZE_CLICKS:** The change falls on 2026-12-01, inside last week. Generic cost per conversion rose from **$35.77** to **$60.96** in the before/after window, and CPC and conversion rate moved the way a loss of CPA targeting would predict. The change in Generic's cost per conversion exceeds the control's by **+50.6 pp** [E7]. The Generic keyword negative (acme-chg-0012) came later and covers only two days, so it cannot explain the week's rise. The control group includes Brand, which was also cut that week, so the control is not clean. _(E7: before 2026-11-24 to 2026-11-30 vs after 2026-12-02 to 2026-12-06 (around acme-chg-0010))_
- **Supported — acme-chg-0011: Search - Brand daily budget cut:** Brand lost impression share to budget rose from **3.0%** to **25.1%** after the cut, and Brand clicks per day fell **-29.0%** against a control that was flat on clicks [E8]. The effect on the blended figure comes from losing low-cost Brand conversions (click-volume effect **+$1.44**). The Brand ad copy change (acme-chg-0009) was made a week earlier and shows no adverse effect, so it does not explain this [E10]. [E2] _(E8: before 2026-11-25 to 2026-12-01 vs after 2026-12-03 to 2026-12-06 (around acme-chg-0011))_
- **Cannot be determined — acme-chg-0012: negative keyword 'free' (broad) added to Search - Generic:** The change was made on 2026-12-04, so only two days of data follow it. Those days overlap with the bidding change's effect. Its only attributed share is shared with acme-chg-0010 [E9][E14].
- **Ruled out — acme-chg-0009 and acme-chg-0008: Brand ad copy changes:** Both changes were made before last week. After acme-chg-0009, Brand cost per conversion went from **$5.08** to **$4.90**, a slight improvement. After acme-chg-0008 it went from **$5.05** to **$5.08**, essentially flat [E10][E11]. _(E10: before 2026-11-18 to 2026-11-24 vs after 2026-11-26 to 2026-12-02 (around acme-chg-0009); E11: before 2026-11-10 to 2026-11-16 vs after 2026-11-18 to 2026-11-24 (around acme-chg-0008))_
- **Ruled out — acme-chg-0002: attribution model change to DATA_DRIVEN (2026-10-20):** It happened five weeks before the compared weeks. Weekly cost per conversion stayed in a narrow band through the weeks that followed, and the daily Ads-to-GA4 ratio is stable across last week [E5][E12]. It still means weeks before and after 2026-10-20 are not strictly like-for-like [E6].
- **Cannot be determined — Unexplained remainder / other factors:** No listed change accounts for the remaining share. Brand's conversion rate also slipped from **10.3%** to **9.7%**, which no change explains. There is no evidence available here to support seasonality or competition as causes [E2][E14]. [E1]

### How the change breaks down

**Change in cost_per_conversion by cause (from E2)**

| cause | assumed to act through | contribution | share of change | second estimate |
|---|---|---|---|---|
| acme-chg-0010 (bidding, Search - Generic) | Search - Generic · conversion rate, Search - Generic · CPC | +$2.39 | 49% | 56% |
| Shared by acme-chg-0010 + acme-chg-0012 (cannot be split) | Search - Generic · click volume | +$0.21 | 4% | 5% |
| acme-chg-0011 (budget, Search - Brand) | Search - Brand · click volume | +$1.44 | 30% | 35% |
| Not explained by any listed change | everything else | +$0.81 | 17% |  |
| Rounding remainder (display only) |  | -$0.01 |  |  |
| TOTAL CHANGE |  | +$4.84 | 100% |  |

_[E14] ASSUMPTION: each kind of change acts through fixed parts of its campaign's contribution (bidding: click volume, CPC, conversion rate; budget: click volume; keyword: click volume; status: click volume, CPC, conversion rate; landing_page: conversion rate; ad: conversion rate; tracking: conversion rate; uncategorised: click volume, CPC, conversion rate; tracking on every campaign). Under that assumption, contribution = sum of those cells of the exact midpoint split, and not explained = total change minus all attributed cells, so the rows add up to the total. Cells claimed by two changes are shown as shared; a cell that moved against the overall change is never credited. Second estimate: for a conversion-tracking change, measured from the data as the change in the metric if Google Ads conversions had moved like GA4 Google Ads-paid key events (GA4 does not see Ads counting changes); for other changes, only that change's cells put back to period A (same assumption, different arithmetic). Second estimates do not add up. Week B is not split into days before and after each change._

**Contribution to the change in cost_per_conversion by campaign**

| segment | cost A | cost B | conversions A | conversions B | contribution | share of change |
|---|---|---|---|---|---|---|
| Search - Generic | $3,333.62 | $4,065.83 | 92.02 | 74.68 | +$2.60 | 53.7% |
| Search - Brand | $1,595.25 | $1,319.64 | 331.43 | 258.47 | +$2.16 | 44.5% |
| Search - Competitor | $675.95 | $703.52 | 9.59 | 9.19 | +$0.09 | 1.8% |
| Rounding remainder (display only) |  |  |  |  | -$0.01 |  |
| TOTAL CHANGE |  |  |  |  | +$4.84 | 100.0% |

**Factor split of each segment's contribution to cost_per_conversion**

| segment | click volume effect | CPC effect | conversion-rate effect | total |
|---|---|---|---|---|
| Search - Generic | +$0.21 | +$1.59 | +$0.79 | +$2.60 |
| Search - Brand | +$1.44 | -$0.02 | +$0.74 | +$2.16 |
| Search - Competitor | -$0.02 | +$0.10 | +$0.01 | +$0.09 |

_[E2] cost_per_conversion = sum(cost) / sum(conversions). Contribution of segment s = dcost_s x (1/conversions_A + 1/conversions_B)/2 - dconversions_s x (cost_A + cost_B) / (2 x conversions_A x conversions_B), times 1. This is an exact identity: contributions sum to the total change; only display rounding remains. Factor split per segment (midpoint weights, also exact): cost = clicks x CPC and conversions = clicks x conversion rate, giving click-volume, CPC and conversion-rate effects._

### Gaps, assumptions and data-quality flags

- The by-cause shares rest on an assumption about how each kind of change acts (bidding on conversion rate and CPC, budget on click volume). Treat them as approximate; the second-method shares are given alongside [E14].
- The before/after controls are the other Search campaigns, which were themselves changed in the same week (Brand cut, Generic bid change). So each control is partly contaminated [E7][E8].
- Flag: acme-chg-0002 changed conversion tracking (attribution model) on 2026-10-20. It is outside the compared weeks but inside the weekly trend, so earlier weeks are not strictly like-for-like [E6].
- Flag: the overlapping changes acme-chg-0010 and acme-chg-0012 (Generic), and acme-chg-0009 and acme-chg-0011 (Brand), are in nearby windows [E7][E8][E9][E10].
- Flag: the comparison week was the lowest of the previous seven weeks, which exaggerates the week-over-week change [E5].
- Ads and GA4 differ in level, as GA4 google / cpc has no campaign dimension and is compared with all campaigns. Both fell by a similar amount [E12].
- The change history shows no event that explains Brand's drop in conversion rate or the unexplained remainder [E2][E14].
- `COMPARISON_WEEK_EXTREME` (info, raised by code in [E5]): The comparison week (week before last) had the lowest cost_per_conversion of the previous 7 weeks, which exaggerates a week-over-week change; also compare with the mean.
- `TRACKING_CHANGE_EARLIER` (high, raised by code in [E6]): acme-chg-0002 changed conversion tracking (ATTRIBUTION_MODEL: LAST_CLICK → DATA_DRIVEN) on 2026-10-20 11:20 EDT: outside the compared weeks but inside the weekly trend, so weeks before and after it are not like-for-like.
- `OVERLAPPING_CHANGES` (high, raised by code in [E7]): Other changes in the same window may confound acme-chg-0010: acme-chg-0012 (keyword, Search - Generic, 2026-12-04 05:15 EST)
- `OVERLAPPING_CHANGES` (high, raised by code in [E8]): Other changes in the same window may confound acme-chg-0011: acme-chg-0009 (ad, Brand RSA #3, 2026-11-25 06:02 EST)
- `OVERLAPPING_CHANGES` (high, raised by code in [E9]): Other changes in the same window may confound acme-chg-0012: acme-chg-0010 (bidding, Search - Generic, 2026-12-01 09:05 EST)
- `OVERLAPPING_CHANGES` (high, raised by code in [E10]): Other changes in the same window may confound acme-chg-0009: acme-chg-0011 (budget, Search - Brand, 2026-12-02 04:30 EST)
- `NON_PAID_MIX` (info, raised by code in [E12]): The change in non-paid GA4 key events is driven mainly by email (95.9% of the non-paid change). Organic search, the best proxy for underlying demand, changed +5.3%. Do not read the non-paid total as a demand signal; name the channel.
- `GA4_NO_CAMPAIGN_DIMENSION` (info, raised by code in [E12]): GA4 data has no campaign dimension: SEARCH campaigns cannot be isolated in GA4, so GA4 google / cpc is compared with all Google Ads campaigns.

### What to tell the client

> Last week the cost per conversion on our Search campaigns rose from **$12.94** to **$17.79**. This is well above the normal range of recent weeks. Two campaign changes made that week account for most of the rise. First, we switched Search - Generic from a cost-per-conversion target to maximising clicks. Clicks became pricier and fewer of them converted, so Generic's cost per conversion went from **$36.23** to **$54.44**. Second, the Search - Brand daily budget was lowered from **$300.00** to **$220.00**. Brand conversions are our cheapest, so fewer of them pushed the blended average up, even though Brand's own cost per conversion barely changed. Conversion tracking looks consistent between Google Ads and GA4, and organic search demand did not fall. A smaller part of the rise is not explained by any change we can identify, and we will keep monitoring it. We recommend reviewing whether the Generic bidding strategy should return to a conversion target, and whether the Brand budget should be restored. Both are your decision.

_Comparison periods: current period B = 2026-11-30 to 2026-12-06, compared with A = 2026-11-23 to 2026-11-29._

### Sources

- **[E1]** `ads_campaign_metrics` (data) · params `{"client_id": "acme", "group_by": "campaign", "campaign_type": "SEARCH", "via": "investigate_metric_change"}`
  - Filters: ads_campaign_daily; A = 2026-11-23 to 2026-11-29, B = 2026-11-30 to 2026-12-06; campaign_type = SEARCH
  - Source ads_campaign_daily.row_id: acme-adscamp-000337..000342, acme-adscamp-000345..000350, acme-adscamp-000353..000358, acme-adscamp-000361..000366, acme-adscamp-000369..000374, acme-adscamp-000377..000382 (+8 more ranges) — 84 IDs
  - Calculation: Sums per group and period in SQL; ratios computed in Python Decimal from the sums (cost/conversions, cost/clicks, conversions/clicks, clicks/impressions); impression share = impressions / eligible impressions.
  <details><summary>Query</summary>

```sql
SELECT "campaign_name", sum(impressions) AS impressions, sum(clicks) AS clicks, sum(cost) AS cost, sum(conversions) AS conversions, sum(conversions_value) AS conversions_value, count(*) AS n_rows, count(DISTINCT date) AS n_days, list(row_id ORDER BY row_id) AS row_ids , sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share END) AS eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_budget_lost_impression_share END) AS budget_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_rank_lost_impression_share END) AS rank_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions END) AS share_impressions FROM ads_campaign_daily WHERE date BETWEEN '2026-11-23' AND '2026-11-29' AND upper(campaign_type) = upper('SEARCH') GROUP BY "campaign_name" ORDER BY "campaign_name"
-- +1 more query of the same form (other period / group); all SQL: GET /sessions/tr-acme-01/evidence/E1?client_id=<client>
```
</details>
- **[E5]** `weekly_trend` (data) · params `{"client_id": "acme", "metric": "cost_per_conversion", "campaign_type": "SEARCH", "via": "investigate_metric_change"}`
  - Filters: ads_campaign_daily; complete Mon-Sun weeks 2026-10-12 to 2026-12-06; campaign_type = SEARCH
  - Source ads_campaign_daily.row_id: acme-adscamp-000001..000006, acme-adscamp-000009..000014, acme-adscamp-000017..000022, acme-adscamp-000025..000030, acme-adscamp-000033..000038, acme-adscamp-000041..000046 (+50 more ranges) — 336 IDs
  - Calculation: cost_per_conversion per complete week from weekly sums; week-over-week % changes; range of the weeks before the latest week.
  <details><summary>Query</summary>

```sql
SELECT sum(impressions) AS impressions, sum(clicks) AS clicks, sum(cost) AS cost, sum(conversions) AS conversions, sum(conversions_value) AS conversions_value, count(*) AS n_rows, count(DISTINCT date) AS n_days, list(row_id ORDER BY row_id) AS row_ids , sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share END) AS eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_budget_lost_impression_share END) AS budget_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_rank_lost_impression_share END) AS rank_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions END) AS share_impressions FROM ads_campaign_daily WHERE date BETWEEN '2026-10-12' AND '2026-10-18' AND upper(campaign_type) = upper('SEARCH')
-- +1 more query of the same form (other period / group); all SQL: GET /sessions/tr-acme-01/evidence/E5?client_id=<client>
```
</details>
- **[E2]** `decompose_metric_change` (data) · params `{"client_id": "acme", "metric": "cost_per_conversion", "campaign_type": "SEARCH", "via": "investigate_metric_change", "segment_by": "campaign"}`
  - Filters: ads_campaign_daily; A = 2026-11-23 to 2026-11-29, B = 2026-11-30 to 2026-12-06; segment_by = campaign; campaign_type = SEARCH
  - Source ads_campaign_daily.row_id: acme-adscamp-000337..000342, acme-adscamp-000345..000350, acme-adscamp-000353..000358, acme-adscamp-000361..000366, acme-adscamp-000369..000374, acme-adscamp-000377..000382 (+8 more ranges) — 84 IDs
  - Calculation: cost_per_conversion = sum(cost) / sum(conversions). Contribution of segment s = dcost_s x (1/conversions_A + 1/conversions_B)/2 - dconversions_s x (cost_A + cost_B) / (2 x conversions_A x conversions_B), times 1. This is an exact identity: contributions sum to the total change; only display rounding remains. Factor split per segment (midpoint weights, also exact): cost = clicks x CPC and conversions = clicks x conversion rate, giving click-volume, CPC and conversion-rate effects.
  <details><summary>Query</summary>

```sql
SELECT "campaign_name", sum(impressions) AS impressions, sum(clicks) AS clicks, sum(cost) AS cost, sum(conversions) AS conversions, sum(conversions_value) AS conversions_value, count(*) AS n_rows, count(DISTINCT date) AS n_days, list(row_id ORDER BY row_id) AS row_ids , sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share END) AS eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_budget_lost_impression_share END) AS budget_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_rank_lost_impression_share END) AS rank_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions END) AS share_impressions FROM ads_campaign_daily WHERE date BETWEEN '2026-11-23' AND '2026-11-29' AND upper(campaign_type) = upper('SEARCH') GROUP BY "campaign_name" ORDER BY "campaign_name"
-- +1 more query of the same form (other period / group); all SQL: GET /sessions/tr-acme-01/evidence/E2?client_id=<client>
```
</details>
- **[E7]** `change_event_impact` (data) · params `{"client_id": "acme", "change_event_id": "acme-chg-0010", "via": "investigate_metric_change"}`
  - Filters: ads_campaign_daily; event acme-chg-0010 on 2026-12-01 (2026-12-01 09:05 EST); before = 2026-11-24 to 2026-11-30 (7 days), after = 2026-12-02 to 2026-12-06 (5 days); event day excluded as partial; volumes are per-day averages
  - Source ads_campaign_daily.row_id: acme-adscamp-000345..000350, acme-adscamp-000353..000358, acme-adscamp-000361..000366, acme-adscamp-000369..000374, acme-adscamp-000377..000382, acme-adscamp-000385..000390 (+6 more ranges) — 72 IDs
  - Source ads_change_history.change_event_id: acme-chg-0010, acme-chg-0012 — 2 IDs
  - Calculation: Daily averages for volumes (sum / days); ratios from period sums; % change after vs before; difference between the changed campaign's % change and the control's % change.
  <details><summary>Query</summary>

```sql
SELECT sum(impressions) AS impressions, sum(clicks) AS clicks, sum(cost) AS cost, sum(conversions) AS conversions, sum(conversions_value) AS conversions_value, count(*) AS n_rows, count(DISTINCT date) AS n_days, list(row_id ORDER BY row_id) AS row_ids , sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share END) AS eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_budget_lost_impression_share END) AS budget_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_rank_lost_impression_share END) AS rank_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions END) AS share_impressions FROM ads_campaign_daily WHERE date BETWEEN '2026-11-24' AND '2026-11-30' AND campaign_name = 'Search - Generic'
-- +3 more queries of the same form (other period / group); all SQL: GET /sessions/tr-acme-01/evidence/E7?client_id=<client>
```
</details>
- **[E6]** `ads_change_history` (data) · params `{"client_id": "acme", "via": "investigate_metric_change"}`
  - Filters: ads_change_history; local dates 2026-11-16 to 2026-12-06 (America/New_York): the two periods plus one week before
  - Source ads_change_history.change_event_id: acme-chg-0002, acme-chg-0008..0012 — 6 IDs
  - Calculation: Category, campaign mapping, local time and weekday derived in Python; user emails withheld.
  <details><summary>Query</summary>

```sql
SELECT * FROM ads_change_history ORDER BY timestamp_utc, change_event_id
```
</details>
- **[E8]** `change_event_impact` (data) · params `{"client_id": "acme", "change_event_id": "acme-chg-0011", "via": "investigate_metric_change"}`
  - Filters: ads_campaign_daily; event acme-chg-0011 on 2026-12-02 (2026-12-02 04:30 EST); before = 2026-11-25 to 2026-12-01 (7 days), after = 2026-12-03 to 2026-12-06 (4 days); event day excluded as partial; volumes are per-day averages
  - Source ads_campaign_daily.row_id: acme-adscamp-000353..000358, acme-adscamp-000361..000366, acme-adscamp-000369..000374, acme-adscamp-000377..000382, acme-adscamp-000385..000390, acme-adscamp-000393..000398 (+5 more ranges) — 66 IDs
  - Source ads_change_history.change_event_id: acme-chg-0009, acme-chg-0011 — 2 IDs
  - Calculation: Daily averages for volumes (sum / days); ratios from period sums; % change after vs before; difference between the changed campaign's % change and the control's % change.
  <details><summary>Query</summary>

```sql
SELECT sum(impressions) AS impressions, sum(clicks) AS clicks, sum(cost) AS cost, sum(conversions) AS conversions, sum(conversions_value) AS conversions_value, count(*) AS n_rows, count(DISTINCT date) AS n_days, list(row_id ORDER BY row_id) AS row_ids , sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share END) AS eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_budget_lost_impression_share END) AS budget_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_rank_lost_impression_share END) AS rank_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions END) AS share_impressions FROM ads_campaign_daily WHERE date BETWEEN '2026-11-25' AND '2026-12-01' AND campaign_name = 'Search - Brand'
-- +3 more queries of the same form (other period / group); all SQL: GET /sessions/tr-acme-01/evidence/E8?client_id=<client>
```
</details>
- **[E14]** `attribute_causes` (data) · params `{"client_id": "acme", "decomposition_evidence_id": "E2", "change_event_ids": ["acme-chg-0010", "acme-chg-0011", "acme-chg-0012"]}`
  - Filters: cells of E2 (ads_campaign_daily; A = 2026-11-23 to 2026-11-29, B = 2026-11-30 to 2026-12-06; segment_by = campaign; campaign_type = SEARCH)
  - Source ads_campaign_daily.row_id: acme-adscamp-000337..000342, acme-adscamp-000345..000350, acme-adscamp-000353..000358, acme-adscamp-000361..000366, acme-adscamp-000369..000374, acme-adscamp-000377..000382 (+8 more ranges) — 84 IDs
  - Calculation: ASSUMPTION: each kind of change acts through fixed parts of its campaign's contribution (bidding: click volume, CPC, conversion rate; budget: click volume; keyword: click volume; status: click volume, CPC, conversion rate; landing_page: conversion rate; ad: conversion rate; tracking: conversion rate; uncategorised: click volume, CPC, conversion rate; tracking on every campaign). Under that assumption, contribution = sum of those cells of the exact midpoint split, and not explained = total change minus all attributed cells, so the rows add up to the total. Cells claimed by two changes are shown as shared; a cell that moved against the overall change is never credited. Second estimate: for a conversion-tracking change, measured from the data as the change in the metric if Google Ads conversions had moved like GA4 Google Ads-paid key events (GA4 does not see Ads counting changes); for other changes, only that change's cells put back to period A (same assumption, different arithmetic). Second estimates do not add up. Week B is not split into days before and after each change.
- **[E12]** `ads_ga4_crosscheck` (data) · params `{"client_id": "acme", "via": "investigate_metric_change"}`
  - Filters: A = 2026-11-23 to 2026-11-29, B = 2026-11-30 to 2026-12-06; Google Ads conversions (all campaigns and SEARCH only) vs GA4 key events split by traffic class and non-paid channel (google_ads_paid = source 'google' with medium cpc/ppc/paid; other_paid = other paid mediums (e.g. bing/cpc, paid_social, display); non_paid = organic, (direct)/none, referral, email, social; anything else = unclassified; non_paid is split into channels organic_search (medium organic), direct, email, referral and other_non_paid). GA4 has no campaign dimension, so GA4 google / cpc is compared with ALL Google Ads campaigns.
  - Source ads_campaign_daily.row_id: acme-adscamp-000337..000448 — 112 IDs
  - Source ga4_source_medium.row_id: acme-ga4sm-000295..000392 — 98 IDs
  - Calculation: Period sums; % change A→B; gap = Ads % change minus GA4 google_ads_paid % change; daily ratio of Ads conversions to GA4 google_ads_paid key events.
  <details><summary>Query</summary>

```sql
SELECT sum(impressions) AS impressions, sum(clicks) AS clicks, sum(cost) AS cost, sum(conversions) AS conversions, sum(conversions_value) AS conversions_value, count(*) AS n_rows, count(DISTINCT date) AS n_days, list(row_id ORDER BY row_id) AS row_ids , sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share END) AS eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_budget_lost_impression_share END) AS budget_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_rank_lost_impression_share END) AS rank_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions END) AS share_impressions FROM ads_campaign_daily WHERE date BETWEEN '2026-11-23' AND '2026-11-29'
-- +21 more queries of the same form (other period / group); all SQL: GET /sessions/tr-acme-01/evidence/E12?client_id=<client>
```
</details>
- **[E13]** `ga4_landing_page_metrics` (data) · params `{"client_id": "acme", "traffic_classes": ["google_ads_paid"], "via": "investigate_metric_change"}`
  - Filters: ga4_landing_page; A = 2026-11-23 to 2026-11-29, B = 2026-11-30 to 2026-12-06; traffic_class in [google_ads_paid]; traffic classes: google_ads_paid = source 'google' with medium cpc/ppc/paid; other_paid = other paid mediums (e.g. bing/cpc, paid_social, display); non_paid = organic, (direct)/none, referral, email, social; anything else = unclassified; non_paid is split into channels organic_search (medium organic), direct, email, referral and other_non_paid
  - Source ga4_landing_page.row_id: acme-ga4lp-001303..001307, acme-ga4lp-001334..001338, acme-ga4lp-001365..001369, acme-ga4lp-001396..001400, acme-ga4lp-001427..001431, acme-ga4lp-001458..001462 (+8 more ranges) — 70 IDs
  - Calculation: Sums per group in SQL; conversion_rate = key_event_conversions / sessions; revenue_per_session = purchase_revenue / sessions (Python Decimal).
  <details><summary>Query</summary>

```sql
SELECT "landing_page", sum(sessions) AS sessions, sum(total_users) AS total_users, sum(engaged_sessions) AS engaged_sessions, sum(key_event_conversions) AS key_event_conversions, sum(purchase_revenue) AS purchase_revenue, count(*) AS n_rows, count(DISTINCT date) AS n_days, list(row_id ORDER BY row_id) AS row_ids FROM (SELECT *, session_source || ' / ' || session_medium AS source_medium, CASE WHEN lower(session_source) = 'google' AND lower(session_medium) IN ('cpc','ppc','paid','paidsearch','paid_search') THEN 'google_ads_paid' WHEN lower(session_medium) IN ('cpc', 'ppc', 'paid', 'paidsearch', 'paid_search', 'paid_social', 'paidsocial', 'display', 'cpm', 'cpv', 'cpa', 'banner', 'retargeting') THEN 'other_paid' WHEN lower(session_medium) IN ('organic', 'none', '(none)', 'referral', 'email', 'social', 'organic_social', 'sms', 'push', 'newsletter') THEN 'non_paid' ELSE 'unclassified' END AS traffic_class, CASE WHEN (CASE WHEN lower(session_source) = 'google' AND lower(session_medium) IN ('cpc','ppc','paid','paidsearch','paid_search') THEN 'google_ads_paid' WHEN lower(session_medium) IN ('cpc', 'ppc', 'paid', 'paidsearch', 'paid_search', 'paid_social', 'paidsocial', 'display', 'cpm', 'cpv', 'cpa', 'banner', 'retargeting') THEN 'other_paid' WHEN lower(session_medium) IN ('organic', 'none', '(none)', 'referral', 'email', 'social', 'organic_social', 'sms', 'push', 'newsletter') THEN 'non_paid' ELSE 'unclassified' END) <> 'non_paid' THEN (CASE WHEN lower(session_source) = 'google' AND lower(session_medium) IN ('cpc','ppc','paid','paidsearch','paid_search') THEN 'google_ads_paid' WHEN lower(session_medium) IN ('cpc', 'ppc', 'paid', 'paidsearch', 'paid_search', 'paid_social', 'paidsocial', 'display', 'cpm', 'cpv', 'cpa', 'banner', 'retargeting') THEN 'other_paid' WHEN lower(session_medium) IN ('organic', 'none', '(none)', 'referral', 'email', 'social', 'organic_social', 'sms', 'push', 'newsletter') THEN 'non_paid' ELSE 'unclassified' END) WHEN lower(session_medium) = 'organic' THEN 'organic_search' WHEN lower(session_medium) IN ('none', '(none)') OR lower(session_source) = '(direct)' THEN 'direct' WHEN lower(session_medium) IN ('email', 'newsletter') THEN 'email' WHEN lower(session_medium) = 'referral' THEN 'referral' ELSE 'other_non_paid' END AS channel FROM ga4_landing_page) t WHERE date BETWEEN '2026-11-23' AND '2026-11-29' AND traffic_class IN ('google_ads_paid') GROUP BY "landing_page" ORDER BY "landing_page"
-- +1 more query of the same form (other period / group); all SQL: GET /sessions/tr-acme-01/evidence/E13?client_id=<client>
```
</details>
- **[E10]** `change_event_impact` (data) · params `{"client_id": "acme", "change_event_id": "acme-chg-0009", "via": "investigate_metric_change"}`
  - Filters: ads_campaign_daily; event acme-chg-0009 on 2026-11-25 (2026-11-25 06:02 EST); before = 2026-11-18 to 2026-11-24 (7 days), after = 2026-11-26 to 2026-12-02 (7 days); event day excluded as partial; volumes are per-day averages
  - Source ads_campaign_daily.row_id: acme-adscamp-000297..000302, acme-adscamp-000305..000310, acme-adscamp-000313..000318, acme-adscamp-000321..000326, acme-adscamp-000329..000334, acme-adscamp-000337..000342 (+8 more ranges) — 84 IDs
  - Source ads_change_history.change_event_id: acme-chg-0009, acme-chg-0011 — 2 IDs
  - Calculation: Daily averages for volumes (sum / days); ratios from period sums; % change after vs before; difference between the changed campaign's % change and the control's % change.
  <details><summary>Query</summary>

```sql
SELECT sum(impressions) AS impressions, sum(clicks) AS clicks, sum(cost) AS cost, sum(conversions) AS conversions, sum(conversions_value) AS conversions_value, count(*) AS n_rows, count(DISTINCT date) AS n_days, list(row_id ORDER BY row_id) AS row_ids , sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share END) AS eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_budget_lost_impression_share END) AS budget_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_rank_lost_impression_share END) AS rank_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions END) AS share_impressions FROM ads_campaign_daily WHERE date BETWEEN '2026-11-18' AND '2026-11-24' AND campaign_name = 'Search - Brand'
-- +3 more queries of the same form (other period / group); all SQL: GET /sessions/tr-acme-01/evidence/E10?client_id=<client>
```
</details>
- **[E11]** `change_event_impact` (data) · params `{"client_id": "acme", "change_event_id": "acme-chg-0008", "via": "investigate_metric_change"}`
  - Filters: ads_campaign_daily; event acme-chg-0008 on 2026-11-17 (2026-11-17 03:22 EST); before = 2026-11-10 to 2026-11-16 (7 days), after = 2026-11-18 to 2026-11-24 (7 days); event day excluded as partial; volumes are per-day averages
  - Source ads_campaign_daily.row_id: acme-adscamp-000233..000238, acme-adscamp-000241..000246, acme-adscamp-000249..000254, acme-adscamp-000257..000262, acme-adscamp-000265..000270, acme-adscamp-000273..000278 (+8 more ranges) — 84 IDs
  - Source ads_change_history.change_event_id: acme-chg-0008 — 1 IDs
  - Calculation: Daily averages for volumes (sum / days); ratios from period sums; % change after vs before; difference between the changed campaign's % change and the control's % change.
  <details><summary>Query</summary>

```sql
SELECT sum(impressions) AS impressions, sum(clicks) AS clicks, sum(cost) AS cost, sum(conversions) AS conversions, sum(conversions_value) AS conversions_value, count(*) AS n_rows, count(DISTINCT date) AS n_days, list(row_id ORDER BY row_id) AS row_ids , sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share END) AS eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_budget_lost_impression_share END) AS budget_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_rank_lost_impression_share END) AS rank_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions END) AS share_impressions FROM ads_campaign_daily WHERE date BETWEEN '2026-11-10' AND '2026-11-16' AND campaign_name = 'Search - Brand'
-- +3 more queries of the same form (other period / group); all SQL: GET /sessions/tr-acme-01/evidence/E11?client_id=<client>
```
</details>
- **[E9]** `change_event_impact` (data) · params `{"client_id": "acme", "change_event_id": "acme-chg-0012", "via": "investigate_metric_change"}`
  - Filters: ads_campaign_daily; event acme-chg-0012 on 2026-12-04 (2026-12-04 05:15 EST); before = 2026-11-27 to 2026-12-03 (7 days), after = 2026-12-05 to 2026-12-06 (2 days); event day excluded as partial; volumes are per-day averages
  - Source ads_campaign_daily.row_id: acme-adscamp-000369..000374, acme-adscamp-000377..000382, acme-adscamp-000385..000390, acme-adscamp-000393..000398, acme-adscamp-000401..000406, acme-adscamp-000409..000414 (+3 more ranges) — 54 IDs
  - Source ads_change_history.change_event_id: acme-chg-0010, acme-chg-0012 — 2 IDs
  - Calculation: Daily averages for volumes (sum / days); ratios from period sums; % change after vs before; difference between the changed campaign's % change and the control's % change.
  <details><summary>Query</summary>

```sql
SELECT sum(impressions) AS impressions, sum(clicks) AS clicks, sum(cost) AS cost, sum(conversions) AS conversions, sum(conversions_value) AS conversions_value, count(*) AS n_rows, count(DISTINCT date) AS n_days, list(row_id ORDER BY row_id) AS row_ids , sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share END) AS eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_budget_lost_impression_share END) AS budget_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_rank_lost_impression_share END) AS rank_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions END) AS share_impressions FROM ads_campaign_daily WHERE date BETWEEN '2026-11-27' AND '2026-12-03' AND campaign_name = 'Search - Generic'
-- +3 more queries of the same form (other period / group); all SQL: GET /sessions/tr-acme-01/evidence/E9?client_id=<client>
```
</details>

**Figures used** (each computed by the tool named in its evidence record)

| Figure | Value | What it is | Evidence |
|---|---|---|---|
| F9 | $12.94 | TOTAL (filtered) · cost_per_conversion · A | E1 |
| F10 | $17.79 | TOTAL (filtered) · cost_per_conversion · B | E1 |
| F12 | +37.4% | TOTAL (filtered) · cost_per_conversion · % change | E1 |
| F281 | $12.94 | cost_per_conversion · lowest week before latest | E5 |
| F282 | $13.88 | cost_per_conversion · highest week before latest | E5 |
| F283 | $13.38 | cost_per_conversion · mean of weeks before latest | E5 |
| F284 | +33.0% | cost_per_conversion · latest week vs mean of earlier weeks (% change) | E5 |
| F285 | 6.8% | cost_per_conversion · largest absolute WoW % change before latest week | E5 |
| F121 | +$2.60 | Search - Generic · contribution to cost_per_conversion change | E2 |
| F122 | 53.7% | Search - Generic · share of cost_per_conversion change | E2 |
| F127 | +$2.16 | Search - Brand · contribution to cost_per_conversion change | E2 |
| F128 | 44.5% | Search - Brand · share of cost_per_conversion change | E2 |
| F133 | +$0.09 | Search - Competitor · contribution to cost_per_conversion change | E2 |
| F38 | $36.23 | Search - Generic · cost_per_conversion · A | E1 |
| F39 | $54.44 | Search - Generic · cost_per_conversion · B | E1 |
| F49 | +18.0% | Search - Generic · cpc · % change | E1 |
| F50 | 3.3% | Search - Generic · conversion_rate · A | E1 |
| F51 | 2.6% | Search - Generic · conversion_rate · B | E1 |
| F304 | $35.77 | Search - Generic (changed campaign) · cost_per_conversion · A | E7 |
| F305 | $60.96 | Search - Generic (changed campaign) · cost_per_conversion · B | E7 |
| F308 | $1.20 | Search - Generic (changed campaign) · cpc · A | E7 |
| F309 | $1.48 | Search - Generic (changed campaign) · cpc · B | E7 |
| F296 | 13.25 | Search - Generic (changed campaign) · conversions per day · A | E7 |
| F297 | 9.82 | Search - Generic (changed campaign) · conversions per day · B | E7 |
| F353 | +50.6 pp | acme-chg-0010 · cost_per_conversion · changed campaign minus control | E7 |
| F289 | $300.00 | acme-chg-0011 · DAILY_BUDGET · old value | E6 |
| F290 | $220.00 | acme-chg-0011 · DAILY_BUDGET · new value | E6 |
| F383 | 3.0% | Search - Brand (changed campaign) · search_budget_lost_impression_share · A | E8 |
| F384 | 25.1% | Search - Brand (changed campaign) · search_budget_lost_impression_share · B | E8 |
| F371 | -29.0% | Search - Brand (changed campaign) · clicks per day · % change | E8 |
| F372 | $4.79 | Search - Brand (changed campaign) · cost_per_conversion · A | E8 |
| F373 | $5.11 | Search - Brand (changed campaign) · cost_per_conversion · B | E8 |
| F119 | +$4.84 | cost_per_conversion · total change A→B | E2 |
| F775 | +$2.39 | acme-chg-0010 (bidding, Search - Generic) · contribution to the change (attribute_causes) | E14 |
| F776 | 49% | acme-chg-0010 (bidding, Search - Generic) · share of the change (attribute_causes) | E14 |
| F774 | 56% | acme-chg-0010 (bidding, Search - Generic) · share of the change if only it is undone | E14 |
| F783 | +$1.44 | acme-chg-0011 (budget, Search - Brand) · contribution to the change (attribute_causes) | E14 |
| F784 | 30% | acme-chg-0011 (budget, Search - Brand) · share of the change (attribute_causes) | E14 |
| F782 | 35% | acme-chg-0011 (budget, Search - Brand) · share of the change if only it is undone | E14 |
| F779 | +$0.21 | Shared by acme-chg-0010 + acme-chg-0012 (cannot be split) · contribution to the change (attribute_causes) | E14 |
| F780 | 4% | Shared by acme-chg-0010 + acme-chg-0012 (cannot be split) · share of the change (attribute_causes) | E14 |
| F785 | +$0.81 | not explained by any listed change · contribution | E14 |
| F786 | 17% | not explained by any listed change · share of the change | E14 |
| F629 | -19.3% | Google Ads · all campaigns · conversions · % change | E12 |
| F637 | -18.7% | GA4 · google_ads_paid (google / cpc) · key_event_conversions · % change | E12 |
| F715 | 5.5% | TOTAL (filtered) · conversion_rate · A | E13 |
| F716 | 4.6% | TOTAL (filtered) · conversion_rate · B | E13 |
| F657 | -53.9% | GA4 · non_paid · email · key_event_conversions · % change | E12 |
| F649 | +5.3% | GA4 · non_paid · organic_search · key_event_conversions · % change | E12 |
| F145 | +$1.44 | Search - Brand · click-volume effect on cost_per_conversion | E2 |
| F506 | $5.08 | Search - Brand (changed campaign) · cost_per_conversion · A | E10 |
| F507 | $4.90 | Search - Brand (changed campaign) · cost_per_conversion · B | E10 |
| F572 | $5.05 | Search - Brand (changed campaign) · cost_per_conversion · A | E11 |
| F573 | $5.08 | Search - Brand (changed campaign) · cost_per_conversion · B | E11 |
| F79 | 10.3% | Search - Brand · conversion_rate · A | E1 |
| F80 | 9.7% | Search - Brand · conversion_rate · B | E1 |


_Verification: 56 figures and 12 citations checked against tool output; every figure above was printed from a tool result._


---

## Turn 2 (completed, model claude-sonnet-5-5, 2 LLM calls, $0.0579)

**Account manager:** Was it the bidding change on Tuesday?

**Agent progress (streamed):**

- _Working on it (model claude-sonnet-5-5; 7 earlier messages in context)._
- _Thinking (model step 1)…_
- verification attempt 1: **REJECTED** (18 figures, 7 citations)
  - caught: headline: figures written in words ('half of') have no tool behind them; use [[F#]] handles for amounts, percentages, ratios and proportions.
  - caught: client_message: figures written in words ('half of') have no tool behind them; use [[F#]] handles for amounts, percentages, ratios and proportions.
- _Thinking (model step 2)…_
- verification attempt 2: **passed** (18 figures, 7 citations)

**Agent answer:**

## Yes, in large part. The Tuesday bidding change on Search - Generic (acme-chg-0010) accounts for roughly **49%** of the rise in cost per conversion by the main method and **56%** by the second method. The Brand budget cut accounts for most of the rest. [E14]

_Client: Acme Outdoor Co (acme) · Google Ads 123-456-7890 · GA4 properties/410001 · currency USD_

Timing and size: the change went live on Tuesday 2026-12-01 at 09:05 EST. Comparing 2026-11-24 to 2026-11-30 with 2026-12-02 to 2026-12-06, Generic cost per conversion went from **$35.77** to **$60.96**. CPC went from **$1.20** to **$1.48**, and conversions per day fell from **13.25** to **9.82** while clicks per day barely moved (**+2.8%**). That pattern fits a switch from a CPA target to click-maximising: the same click volume costs more and converts less [E7]. _(E7: before 2026-11-24 to 2026-11-30 vs after 2026-12-02 to 2026-12-06 (around acme-chg-0010))_

Against the control (the other Search campaigns), Generic's cost per conversion rose **+50.6 pp** more [E7]. The control is imperfect: it includes Brand, whose budget was cut the next day, and Brand's cost per conversion barely moved. The bidding conclusion therefore rests mainly on the Generic before/after pattern and on the by-cause attribution, not on the control alone. _(E7: before 2026-11-24 to 2026-11-30 vs after 2026-12-02 to 2026-12-06 (around acme-chg-0010))_

Size: of the **+$4.84** rise (2026-11-30 to 2026-12-06 vs 2026-11-23 to 2026-11-29), the bidding change accounts for roughly **+$2.39**. A further **+$0.21** (**4%**) is shared with the negative keyword 'free' added on Friday 2026-12-04 (acme-chg-0012) and cannot be split between the two. The negative keyword has only two days of data and overlaps the bidding effect, so I cannot assign it any effect [E14][E9]. [E2]

What the bidding change does not explain: the Brand budget cut on Wednesday 2026-12-02 (acme-chg-0011) accounts for about **+$1.44** (**30%**), and **+$0.81** (**17%**) is not explained by any logged change. The bidding change is therefore the largest single factor, not the only one [E14].

### Suspected causes

| Suspected cause | Label | Contribution | Evidence |
|---|---|---|---|
| acme-chg-0010: Search - Generic bidding changed from TARGET_CPA to MAXIMIZE_CLICKS | **Supported** | About **+$2.39**, roughly **49%** of the **+$4.84** change (2026-11-30 to 2026-12-06 vs 2026-11-23 to 2026-11-29). The second estimate (undoing only this change) is **56%**. | E7, E14, E2 |
| acme-chg-0012: negative keyword 'free' added to Search - Generic (Friday 2026-12-04) | **Cannot be determined** | Shared with the bidding change: **+$0.21** (**4%**). | E9, E14 |

- **Supported — acme-chg-0010: Search - Generic bidding changed from TARGET_CPA to MAXIMIZE_CLICKS:** The Generic shift lines up with the change date and shows in CPC and conversion rate. Generic cost per conversion went from **$35.77** to **$60.96** in the before/after window, against a control with an imperfect baseline [E7]. The negative keyword on Friday 2026-12-04 came later and cannot explain the rise that began earlier in the week. The attribution model change from 2026-10-20 is five weeks earlier and not a candidate for this week's rise [E6]. _(E7: before 2026-11-24 to 2026-11-30 vs after 2026-12-02 to 2026-12-06 (around acme-chg-0010))_
- **Cannot be determined — acme-chg-0012: negative keyword 'free' added to Search - Generic (Friday 2026-12-04):** Only two days of data follow it and they overlap the bidding effect. Its only attributed share is shared with acme-chg-0010 [E9][E14].

### How the change breaks down

**Change in cost_per_conversion by cause (from E2)**

| cause | assumed to act through | contribution | share of change | second estimate |
|---|---|---|---|---|
| acme-chg-0010 (bidding, Search - Generic) | Search - Generic · conversion rate, Search - Generic · CPC | +$2.39 | 49% | 56% |
| Shared by acme-chg-0010 + acme-chg-0012 (cannot be split) | Search - Generic · click volume | +$0.21 | 4% | 5% |
| acme-chg-0011 (budget, Search - Brand) | Search - Brand · click volume | +$1.44 | 30% | 35% |
| Not explained by any listed change | everything else | +$0.81 | 17% |  |
| Rounding remainder (display only) |  | -$0.01 |  |  |
| TOTAL CHANGE |  | +$4.84 | 100% |  |

_[E14] ASSUMPTION: each kind of change acts through fixed parts of its campaign's contribution (bidding: click volume, CPC, conversion rate; budget: click volume; keyword: click volume; status: click volume, CPC, conversion rate; landing_page: conversion rate; ad: conversion rate; tracking: conversion rate; uncategorised: click volume, CPC, conversion rate; tracking on every campaign). Under that assumption, contribution = sum of those cells of the exact midpoint split, and not explained = total change minus all attributed cells, so the rows add up to the total. Cells claimed by two changes are shown as shared; a cell that moved against the overall change is never credited. Second estimate: for a conversion-tracking change, measured from the data as the change in the metric if Google Ads conversions had moved like GA4 Google Ads-paid key events (GA4 does not see Ads counting changes); for other changes, only that change's cells put back to period A (same assumption, different arithmetic). Second estimates do not add up. Week B is not split into days before and after each change._

### Gaps, assumptions and data-quality flags

- The shares assume bidding acts through CPC and conversion rate, and budget acts through click volume. Treat them as approximate [E14].
- The control campaigns were also changed that week (Brand budget), so each before/after comparison is partly contaminated [E7][E8].
- The negative keyword overlaps the bidding change, so their effects cannot be separated [E9][E14].
- The comparison week was the lowest of the previous seven weeks, which exaggerates the week-over-week figure [E5].
- `COMPARISON_WEEK_EXTREME` (info, raised by code in [E5]): The comparison week (week before last) had the lowest cost_per_conversion of the previous 7 weeks, which exaggerates a week-over-week change; also compare with the mean.
- `TRACKING_CHANGE_EARLIER` (high, raised by code in [E6]): acme-chg-0002 changed conversion tracking (ATTRIBUTION_MODEL: LAST_CLICK → DATA_DRIVEN) on 2026-10-20 11:20 EDT: outside the compared weeks but inside the weekly trend, so weeks before and after it are not like-for-like.
- `OVERLAPPING_CHANGES` (high, raised by code in [E7]): Other changes in the same window may confound acme-chg-0010: acme-chg-0012 (keyword, Search - Generic, 2026-12-04 05:15 EST)
- `OVERLAPPING_CHANGES` (high, raised by code in [E8]): Other changes in the same window may confound acme-chg-0011: acme-chg-0009 (ad, Brand RSA #3, 2026-11-25 06:02 EST)
- `OVERLAPPING_CHANGES` (high, raised by code in [E9]): Other changes in the same window may confound acme-chg-0012: acme-chg-0010 (bidding, Search - Generic, 2026-12-01 09:05 EST)

### What to tell the client

> The main driver of last week's rise was the Tuesday switch of Search - Generic from a cost-per-conversion target to maximising clicks. Generic's cost per conversion rose from **$35.77** to **$60.96** after the switch, because clicks cost more and fewer of them converted. By our estimate this accounts for **49%** of the overall increase. Most of the remainder comes from the lower Brand daily budget the next day, which reduced our cheapest conversions. We recommend reviewing whether Generic should return to a conversion target.

_Comparison periods: current period B = 2026-11-30 to 2026-12-06, compared with A = 2026-11-23 to 2026-11-29._

### Sources

- **[E14]** `attribute_causes` (data) · params `{"client_id": "acme", "decomposition_evidence_id": "E2", "change_event_ids": ["acme-chg-0010", "acme-chg-0011", "acme-chg-0012"]}`
  - Filters: cells of E2 (ads_campaign_daily; A = 2026-11-23 to 2026-11-29, B = 2026-11-30 to 2026-12-06; segment_by = campaign; campaign_type = SEARCH)
  - Source ads_campaign_daily.row_id: acme-adscamp-000337..000342, acme-adscamp-000345..000350, acme-adscamp-000353..000358, acme-adscamp-000361..000366, acme-adscamp-000369..000374, acme-adscamp-000377..000382 (+8 more ranges) — 84 IDs
  - Calculation: ASSUMPTION: each kind of change acts through fixed parts of its campaign's contribution (bidding: click volume, CPC, conversion rate; budget: click volume; keyword: click volume; status: click volume, CPC, conversion rate; landing_page: conversion rate; ad: conversion rate; tracking: conversion rate; uncategorised: click volume, CPC, conversion rate; tracking on every campaign). Under that assumption, contribution = sum of those cells of the exact midpoint split, and not explained = total change minus all attributed cells, so the rows add up to the total. Cells claimed by two changes are shown as shared; a cell that moved against the overall change is never credited. Second estimate: for a conversion-tracking change, measured from the data as the change in the metric if Google Ads conversions had moved like GA4 Google Ads-paid key events (GA4 does not see Ads counting changes); for other changes, only that change's cells put back to period A (same assumption, different arithmetic). Second estimates do not add up. Week B is not split into days before and after each change.
- **[E7]** `change_event_impact` (data) · params `{"client_id": "acme", "change_event_id": "acme-chg-0010", "via": "investigate_metric_change"}`
  - Filters: ads_campaign_daily; event acme-chg-0010 on 2026-12-01 (2026-12-01 09:05 EST); before = 2026-11-24 to 2026-11-30 (7 days), after = 2026-12-02 to 2026-12-06 (5 days); event day excluded as partial; volumes are per-day averages
  - Source ads_campaign_daily.row_id: acme-adscamp-000345..000350, acme-adscamp-000353..000358, acme-adscamp-000361..000366, acme-adscamp-000369..000374, acme-adscamp-000377..000382, acme-adscamp-000385..000390 (+6 more ranges) — 72 IDs
  - Source ads_change_history.change_event_id: acme-chg-0010, acme-chg-0012 — 2 IDs
  - Calculation: Daily averages for volumes (sum / days); ratios from period sums; % change after vs before; difference between the changed campaign's % change and the control's % change.
  <details><summary>Query</summary>

```sql
SELECT sum(impressions) AS impressions, sum(clicks) AS clicks, sum(cost) AS cost, sum(conversions) AS conversions, sum(conversions_value) AS conversions_value, count(*) AS n_rows, count(DISTINCT date) AS n_days, list(row_id ORDER BY row_id) AS row_ids , sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share END) AS eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_budget_lost_impression_share END) AS budget_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_rank_lost_impression_share END) AS rank_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions END) AS share_impressions FROM ads_campaign_daily WHERE date BETWEEN '2026-11-24' AND '2026-11-30' AND campaign_name = 'Search - Generic'
-- +3 more queries of the same form (other period / group); all SQL: GET /sessions/tr-acme-01/evidence/E7?client_id=<client>
```
</details>
- **[E2]** `decompose_metric_change` (data) · params `{"client_id": "acme", "metric": "cost_per_conversion", "campaign_type": "SEARCH", "via": "investigate_metric_change", "segment_by": "campaign"}`
  - Filters: ads_campaign_daily; A = 2026-11-23 to 2026-11-29, B = 2026-11-30 to 2026-12-06; segment_by = campaign; campaign_type = SEARCH
  - Source ads_campaign_daily.row_id: acme-adscamp-000337..000342, acme-adscamp-000345..000350, acme-adscamp-000353..000358, acme-adscamp-000361..000366, acme-adscamp-000369..000374, acme-adscamp-000377..000382 (+8 more ranges) — 84 IDs
  - Calculation: cost_per_conversion = sum(cost) / sum(conversions). Contribution of segment s = dcost_s x (1/conversions_A + 1/conversions_B)/2 - dconversions_s x (cost_A + cost_B) / (2 x conversions_A x conversions_B), times 1. This is an exact identity: contributions sum to the total change; only display rounding remains. Factor split per segment (midpoint weights, also exact): cost = clicks x CPC and conversions = clicks x conversion rate, giving click-volume, CPC and conversion-rate effects.
  <details><summary>Query</summary>

```sql
SELECT "campaign_name", sum(impressions) AS impressions, sum(clicks) AS clicks, sum(cost) AS cost, sum(conversions) AS conversions, sum(conversions_value) AS conversions_value, count(*) AS n_rows, count(DISTINCT date) AS n_days, list(row_id ORDER BY row_id) AS row_ids , sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share END) AS eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_budget_lost_impression_share END) AS budget_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_rank_lost_impression_share END) AS rank_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions END) AS share_impressions FROM ads_campaign_daily WHERE date BETWEEN '2026-11-23' AND '2026-11-29' AND upper(campaign_type) = upper('SEARCH') GROUP BY "campaign_name" ORDER BY "campaign_name"
-- +1 more query of the same form (other period / group); all SQL: GET /sessions/tr-acme-01/evidence/E2?client_id=<client>
```
</details>
- **[E5]** `weekly_trend` (data) · params `{"client_id": "acme", "metric": "cost_per_conversion", "campaign_type": "SEARCH", "via": "investigate_metric_change"}`
  - Filters: ads_campaign_daily; complete Mon-Sun weeks 2026-10-12 to 2026-12-06; campaign_type = SEARCH
  - Source ads_campaign_daily.row_id: acme-adscamp-000001..000006, acme-adscamp-000009..000014, acme-adscamp-000017..000022, acme-adscamp-000025..000030, acme-adscamp-000033..000038, acme-adscamp-000041..000046 (+50 more ranges) — 336 IDs
  - Calculation: cost_per_conversion per complete week from weekly sums; week-over-week % changes; range of the weeks before the latest week.
  <details><summary>Query</summary>

```sql
SELECT sum(impressions) AS impressions, sum(clicks) AS clicks, sum(cost) AS cost, sum(conversions) AS conversions, sum(conversions_value) AS conversions_value, count(*) AS n_rows, count(DISTINCT date) AS n_days, list(row_id ORDER BY row_id) AS row_ids , sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share END) AS eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_budget_lost_impression_share END) AS budget_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_rank_lost_impression_share END) AS rank_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions END) AS share_impressions FROM ads_campaign_daily WHERE date BETWEEN '2026-10-12' AND '2026-10-18' AND upper(campaign_type) = upper('SEARCH')
-- +1 more query of the same form (other period / group); all SQL: GET /sessions/tr-acme-01/evidence/E5?client_id=<client>
```
</details>
- **[E6]** `ads_change_history` (data) · params `{"client_id": "acme", "via": "investigate_metric_change"}`
  - Filters: ads_change_history; local dates 2026-11-16 to 2026-12-06 (America/New_York): the two periods plus one week before
  - Source ads_change_history.change_event_id: acme-chg-0002, acme-chg-0008..0012 — 6 IDs
  - Calculation: Category, campaign mapping, local time and weekday derived in Python; user emails withheld.
  <details><summary>Query</summary>

```sql
SELECT * FROM ads_change_history ORDER BY timestamp_utc, change_event_id
```
</details>
- **[E8]** `change_event_impact` (data) · params `{"client_id": "acme", "change_event_id": "acme-chg-0011", "via": "investigate_metric_change"}`
  - Filters: ads_campaign_daily; event acme-chg-0011 on 2026-12-02 (2026-12-02 04:30 EST); before = 2026-11-25 to 2026-12-01 (7 days), after = 2026-12-03 to 2026-12-06 (4 days); event day excluded as partial; volumes are per-day averages
  - Source ads_campaign_daily.row_id: acme-adscamp-000353..000358, acme-adscamp-000361..000366, acme-adscamp-000369..000374, acme-adscamp-000377..000382, acme-adscamp-000385..000390, acme-adscamp-000393..000398 (+5 more ranges) — 66 IDs
  - Source ads_change_history.change_event_id: acme-chg-0009, acme-chg-0011 — 2 IDs
  - Calculation: Daily averages for volumes (sum / days); ratios from period sums; % change after vs before; difference between the changed campaign's % change and the control's % change.
  <details><summary>Query</summary>

```sql
SELECT sum(impressions) AS impressions, sum(clicks) AS clicks, sum(cost) AS cost, sum(conversions) AS conversions, sum(conversions_value) AS conversions_value, count(*) AS n_rows, count(DISTINCT date) AS n_days, list(row_id ORDER BY row_id) AS row_ids , sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share END) AS eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_budget_lost_impression_share END) AS budget_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_rank_lost_impression_share END) AS rank_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions END) AS share_impressions FROM ads_campaign_daily WHERE date BETWEEN '2026-11-25' AND '2026-12-01' AND campaign_name = 'Search - Brand'
-- +3 more queries of the same form (other period / group); all SQL: GET /sessions/tr-acme-01/evidence/E8?client_id=<client>
```
</details>
- **[E9]** `change_event_impact` (data) · params `{"client_id": "acme", "change_event_id": "acme-chg-0012", "via": "investigate_metric_change"}`
  - Filters: ads_campaign_daily; event acme-chg-0012 on 2026-12-04 (2026-12-04 05:15 EST); before = 2026-11-27 to 2026-12-03 (7 days), after = 2026-12-05 to 2026-12-06 (2 days); event day excluded as partial; volumes are per-day averages
  - Source ads_campaign_daily.row_id: acme-adscamp-000369..000374, acme-adscamp-000377..000382, acme-adscamp-000385..000390, acme-adscamp-000393..000398, acme-adscamp-000401..000406, acme-adscamp-000409..000414 (+3 more ranges) — 54 IDs
  - Source ads_change_history.change_event_id: acme-chg-0010, acme-chg-0012 — 2 IDs
  - Calculation: Daily averages for volumes (sum / days); ratios from period sums; % change after vs before; difference between the changed campaign's % change and the control's % change.
  <details><summary>Query</summary>

```sql
SELECT sum(impressions) AS impressions, sum(clicks) AS clicks, sum(cost) AS cost, sum(conversions) AS conversions, sum(conversions_value) AS conversions_value, count(*) AS n_rows, count(DISTINCT date) AS n_days, list(row_id ORDER BY row_id) AS row_ids , sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share END) AS eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_budget_lost_impression_share END) AS budget_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_rank_lost_impression_share END) AS rank_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions END) AS share_impressions FROM ads_campaign_daily WHERE date BETWEEN '2026-11-27' AND '2026-12-03' AND campaign_name = 'Search - Generic'
-- +3 more queries of the same form (other period / group); all SQL: GET /sessions/tr-acme-01/evidence/E9?client_id=<client>
```
</details>

**Figures used** (each computed by the tool named in its evidence record)

| Figure | Value | What it is | Evidence |
|---|---|---|---|
| F776 | 49% | acme-chg-0010 (bidding, Search - Generic) · share of the change (attribute_causes) | E14 |
| F774 | 56% | acme-chg-0010 (bidding, Search - Generic) · share of the change if only it is undone | E14 |
| F304 | $35.77 | Search - Generic (changed campaign) · cost_per_conversion · A | E7 |
| F305 | $60.96 | Search - Generic (changed campaign) · cost_per_conversion · B | E7 |
| F308 | $1.20 | Search - Generic (changed campaign) · cpc · A | E7 |
| F309 | $1.48 | Search - Generic (changed campaign) · cpc · B | E7 |
| F296 | 13.25 | Search - Generic (changed campaign) · conversions per day · A | E7 |
| F297 | 9.82 | Search - Generic (changed campaign) · conversions per day · B | E7 |
| F303 | +2.8% | Search - Generic (changed campaign) · clicks per day · % change | E7 |
| F353 | +50.6 pp | acme-chg-0010 · cost_per_conversion · changed campaign minus control | E7 |
| F119 | +$4.84 | cost_per_conversion · total change A→B | E2 |
| F775 | +$2.39 | acme-chg-0010 (bidding, Search - Generic) · contribution to the change (attribute_causes) | E14 |
| F779 | +$0.21 | Shared by acme-chg-0010 + acme-chg-0012 (cannot be split) · contribution to the change (attribute_causes) | E14 |
| F780 | 4% | Shared by acme-chg-0010 + acme-chg-0012 (cannot be split) · share of the change (attribute_causes) | E14 |
| F783 | +$1.44 | acme-chg-0011 (budget, Search - Brand) · contribution to the change (attribute_causes) | E14 |
| F784 | 30% | acme-chg-0011 (budget, Search - Brand) · share of the change (attribute_causes) | E14 |
| F785 | +$0.81 | not explained by any listed change · contribution | E14 |
| F786 | 17% | not explained by any listed change · share of the change | E14 |


_Verification: 18 figures and 7 citations checked against tool output; every figure above was printed from a tool result. The verifier rejected 1 earlier draft(s): headline: figures written in words ('half of') have no tool behind them; use [[F#]] handles for amounts, percentages, ratios and proportions. | client_message: figures written in words ('half of') have no tool behind them; use [[F#]] handles for amounts, percentages, ratios and proportions._


---

## Turn 3 (completed, model claude-sonnet-5-5, 3 LLM calls, $0.0666)

**Account manager:** Was there any public event last week, like a Google Ads outage or the Black Friday / Cyber Monday period, that could explain part of this?

**Agent progress (streamed):**

- _Working on it (model claude-sonnet-5-5; 12 earlier messages in context)._
- _Thinking (model step 1)…_
- tool call `search_public_context` `{"query": "Google Ads outage or incident December 2026"}`
- tool call `search_public_context` `{"query": "Cyber Monday 2026 date and online ad CPC trends"}`
  - result: evidence W1
  - result: evidence W2
- _Thinking (model step 2)…_
- verification attempt 1: **REJECTED** (11 figures, 8 citations)
  - caught: causes[0].evidence: web evidence [W2] belongs in public_context only.
  - caught: causes[1].evidence: web evidence [W1] belongs in public_context only.
- _Thinking (model step 3)…_
- verification attempt 2: **passed** (11 figures, 6 citations)

**Agent answer:**

## Nothing public explains the rise, and I can't use it as a cause. I found no Google Ads incident, and the Black Friday / Cyber Monday period overlaps the compared weeks. The client data doesn't separate a holiday effect from the two campaign changes.

_Client: Acme Outdoor Co (acme) · Google Ads 123-456-7890 · GA4 properties/410001 · currency USD_

Outage: the public status sources show no Google Ads incident for this period, so there is no sign of a platform problem. Ads and GA4 conversions moved in the same direction, which fits that: Ads fell **-19.3%** and GA4 google / cpc fell **-18.7%** [E12].

Black Friday / Cyber Monday: the sale period falls inside or next to the two compared weeks, so it could in principle have affected competition and CPC. The client data has no evidence that it did. The cost per conversion rise lines up with the bidding change on Search - Generic and the budget cut on Search - Brand, and it is much larger than any earlier week-over-week move (**6.8%**) [E5][E14]. _(E5: complete weeks 2026-10-12 to 2026-12-06)_

What the client data shows: Brand CPC was flat, from **$0.50** to **$0.49**, which a market-wide CPC rise would not produce. Generic CPC rose from **$1.21** to **$1.42**, but the before/after view shows that jump following the bidding change, not just the sale period [E1][E7]. Organic search, the demand proxy, rose **+5.3%**, so there is no sign of a demand drop [E12].

The unexplained part: **+$0.81** (**17%**) of the change is not attributed to any logged change [E14]. Holiday effects could be part of that, but I can't show it. To test it I would need prior-year data for the same weeks, or daily CPC by campaign set against the change dates. Neither is in this dataset.

### Suspected causes

| Suspected cause | Label | Contribution | Evidence |
|---|---|---|---|
| Google Ads platform outage | **Ruled out** | None. | E12 |
| Black Friday / Cyber Monday seasonal competition | **Cannot be determined** | Cannot be quantified. The only part not attributed to any logged change is **+$0.81** (**17%**) of the **+$4.84** rise [E14]. | E1, E7, E14 |

- **Ruled out — Google Ads platform outage:** Ads and GA4 conversions fell by a similar amount and the daily Ads-to-GA4 ratio stayed stable, so there is no sign of a tracking or platform failure in the client data [E12]. Public status sources are listed separately under public context.
- **Cannot be determined — Black Friday / Cyber Monday seasonal competition:** The sale period overlaps the compared weeks, and the client data cannot separate it from the bidding and budget changes. Brand CPC was flat (**$0.50** to **$0.49**), and Generic's jump follows the bidding change [E1][E7]. The missing evidence is prior-year comparison data and daily CPC by campaign.

### How the change breaks down

**Change in cost_per_conversion by cause (from E2)**

| cause | assumed to act through | contribution | share of change | second estimate |
|---|---|---|---|---|
| acme-chg-0010 (bidding, Search - Generic) | Search - Generic · conversion rate, Search - Generic · CPC | +$2.39 | 49% | 56% |
| Shared by acme-chg-0010 + acme-chg-0012 (cannot be split) | Search - Generic · click volume | +$0.21 | 4% | 5% |
| acme-chg-0011 (budget, Search - Brand) | Search - Brand · click volume | +$1.44 | 30% | 35% |
| Not explained by any listed change | everything else | +$0.81 | 17% |  |
| Rounding remainder (display only) |  | -$0.01 |  |  |
| TOTAL CHANGE |  | +$4.84 | 100% |  |

_[E14] ASSUMPTION: each kind of change acts through fixed parts of its campaign's contribution (bidding: click volume, CPC, conversion rate; budget: click volume; keyword: click volume; status: click volume, CPC, conversion rate; landing_page: conversion rate; ad: conversion rate; tracking: conversion rate; uncategorised: click volume, CPC, conversion rate; tracking on every campaign). Under that assumption, contribution = sum of those cells of the exact midpoint split, and not explained = total change minus all attributed cells, so the rows add up to the total. Cells claimed by two changes are shown as shared; a cell that moved against the overall change is never credited. Second estimate: for a conversion-tracking change, measured from the data as the change in the metric if Google Ads conversions had moved like GA4 Google Ads-paid key events (GA4 does not see Ads counting changes); for other changes, only that change's cells put back to period A (same assumption, different arithmetic). Second estimates do not add up. Week B is not split into days before and after each change._

### Gaps, assumptions and data-quality flags

- There is no prior-year data and no daily CPC by campaign in the evidence, so a seasonal effect cannot be tested [E5][E14].
- The before/after controls were themselves affected by account changes that week, so they cannot isolate a market-wide effect [E7][E8].
- The comparison week was the lowest of the previous seven weeks, which exaggerates the week-over-week change [E5].
- `COMPARISON_WEEK_EXTREME` (info, raised by code in [E5]): The comparison week (week before last) had the lowest cost_per_conversion of the previous 7 weeks, which exaggerates a week-over-week change; also compare with the mean.
- `OVERLAPPING_CHANGES` (high, raised by code in [E7]): Other changes in the same window may confound acme-chg-0010: acme-chg-0012 (keyword, Search - Generic, 2026-12-04 05:15 EST)
- `OVERLAPPING_CHANGES` (high, raised by code in [E8]): Other changes in the same window may confound acme-chg-0011: acme-chg-0009 (ad, Brand RSA #3, 2026-11-25 06:02 EST)
- `NON_PAID_MIX` (info, raised by code in [E12]): The change in non-paid GA4 key events is driven mainly by email (95.9% of the non-paid change). Organic search, the best proxy for underlying demand, changed +5.3%. Do not read the non-paid total as a demand signal; name the channel.
- `GA4_NO_CAMPAIGN_DIMENSION` (info, raised by code in [E12]): GA4 data has no campaign dimension: SEARCH campaigns cannot be isolated in GA4, so GA4 google / cpc is compared with all Google Ads campaigns.

### What to tell the client

> We checked for outside factors. We found no Google Ads platform problem. The sale period may have added some competition, but our data doesn't show this, and we won't present it as a cause. The rise in cost per conversion is mainly explained by the two account changes made last week, the Generic bidding switch and the Brand budget reduction. We will keep monitoring to see whether anything else is involved.

### Public context (web search — not the client's data)

- Google Ads status dashboards and third-party status trackers list no incidents or outages for the period. — _Relevant as a check only: it supports ruling out a platform outage. It is not evidence for any cause of the cost per conversion change._ [W2] </go/v1/Ac1SuclEHixUax3byAGjHPmCRul3SbgTpSiwUFsrgM-GGEjWacaj8jaEv-ffwdI_s92qMpmuIXqibIff5byhtgzENi_WhZL1w_duFpEo5_Y8Ic7w1N3ZHIiGiqX57h7bUw06WnE8_N6pa66Zdsx4cL7_APBovaZttrQwricFWgyYoO0BQ5WQIf0WECjLwLeLfCkNF2-nvnyvvQs> </go/v1/Ac1SuclEHixUax3byAGjHPmCRul3SbgTpSiwUFsrga49PFUsAcjSx4PEsuFg31soWhfGxb5MV6zRAE5sU68A-IA3W3NjGHHt20bPNIudXz1_KpL83BPaNw_Etp7lYTuezRECfi3Nw--2XcuDLbfF2P5VEDFd_F92HAQVbwb0_iDRYyrvMqQxbtGncK4DhZcXonvpN2OAITFYmYd8fQs> </go/v1/Ac1SuclEHixUax3byAGjHPmCRul3SbgTpSiwUFsrgkXeJ93L0cID7qvyjkcaFk-f--04AFBtJbbt9-FHPE-NVcYFGMqnzAgr98FwzYq5NrtoaKU2gLMVrpvVS89rmPS3h3_Os1AYbpZNJyBqAkKF-Fbq0o8N63AvJ-oZXSKdudN-WVjx7ZZ2kl7O6qAdBqrp9FCXdexADcZjbNHjP767dT-ZCQ>
- Industry sources place the Black Friday and Cyber Monday sales period in the days around the compared weeks and report higher ad costs on some platforms during it. — _Possibly relevant context, but the reports are general and mostly about social platforms. They are not evidence of an effect on this client, whose data neither confirms nor excludes a sale-period effect._ [W1] </go/v1/AQXgtT5fr-Erax3byAGwCGcVkojvvNKtXgDFWEblgMHXFmEpRrefBTVQKo_8E8xXvtuTtfv-KHizziXnsyutrNuFGbyORxNTFkaO28x8ogyJymaNZJMtHdhnfRRdG67h39QSOztqxnuBHgT5ameAyVqp3pmEeNYjHzL2EAPQBazTxj8Bx5r7AF4PgoX0D0spRKRd0c8vcM2FJV4VIuZaDg> </go/v1/AQXgtT5fr-Erax3byAGwCGcVkojvvNKtXgDFWEblgUBP-v6GtjD9aVYhNrGO-2CCrbsLmGpnRSEghDzPCBMYziU6iJLdtdGFMYvO-oQ3hfgpiJVDiKXD915B_TM_bNc6dbiC2EFqSgaJXEbQVIjX-dnh3HZ0NXBusW6BqhcOAtVsyY3G0f_7BtIz9SV-wsg-ATaH07P7D20knaHQ-s04ucZ5vsH57Uhf2yoAiEkSRm6nnkP_ogY> </go/v1/AQXgtT5fr-Erax3byAGwCGcVkojvvNKtXgDFWEblgkO4xN-5IsG67ukQeF5IE5XR9sfHMPSqmcpZTneuXEfa9wedtu-4gV4nSdDRcMp39pjHGhB_GHKkBG7umTQuUTSM4M10EiXCcM_uh7oyNRsFQV8nkFkPgKiLQILFOomMm5GITehnFfQHDHGNoC5TZokAPbgYazViZgVj3D8vMOIAgg8vtlJYo--DcGnlfbritbKtpWZx-GsqEIbRdoiHCFhTIFoLB_55-mRGrtvuP99PTLnuo9HWHq4M>

_Comparison periods: current period B = 2026-11-30 to 2026-12-06, compared with A = 2026-11-23 to 2026-11-29._

### Sources

- **[E12]** `ads_ga4_crosscheck` (data) · params `{"client_id": "acme", "via": "investigate_metric_change"}`
  - Filters: A = 2026-11-23 to 2026-11-29, B = 2026-11-30 to 2026-12-06; Google Ads conversions (all campaigns and SEARCH only) vs GA4 key events split by traffic class and non-paid channel (google_ads_paid = source 'google' with medium cpc/ppc/paid; other_paid = other paid mediums (e.g. bing/cpc, paid_social, display); non_paid = organic, (direct)/none, referral, email, social; anything else = unclassified; non_paid is split into channels organic_search (medium organic), direct, email, referral and other_non_paid). GA4 has no campaign dimension, so GA4 google / cpc is compared with ALL Google Ads campaigns.
  - Source ads_campaign_daily.row_id: acme-adscamp-000337..000448 — 112 IDs
  - Source ga4_source_medium.row_id: acme-ga4sm-000295..000392 — 98 IDs
  - Calculation: Period sums; % change A→B; gap = Ads % change minus GA4 google_ads_paid % change; daily ratio of Ads conversions to GA4 google_ads_paid key events.
  <details><summary>Query</summary>

```sql
SELECT sum(impressions) AS impressions, sum(clicks) AS clicks, sum(cost) AS cost, sum(conversions) AS conversions, sum(conversions_value) AS conversions_value, count(*) AS n_rows, count(DISTINCT date) AS n_days, list(row_id ORDER BY row_id) AS row_ids , sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share END) AS eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_budget_lost_impression_share END) AS budget_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_rank_lost_impression_share END) AS rank_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions END) AS share_impressions FROM ads_campaign_daily WHERE date BETWEEN '2026-11-23' AND '2026-11-29'
-- +21 more queries of the same form (other period / group); all SQL: GET /sessions/tr-acme-01/evidence/E12?client_id=<client>
```
</details>
- **[E5]** `weekly_trend` (data) · params `{"client_id": "acme", "metric": "cost_per_conversion", "campaign_type": "SEARCH", "via": "investigate_metric_change"}`
  - Filters: ads_campaign_daily; complete Mon-Sun weeks 2026-10-12 to 2026-12-06; campaign_type = SEARCH
  - Source ads_campaign_daily.row_id: acme-adscamp-000001..000006, acme-adscamp-000009..000014, acme-adscamp-000017..000022, acme-adscamp-000025..000030, acme-adscamp-000033..000038, acme-adscamp-000041..000046 (+50 more ranges) — 336 IDs
  - Calculation: cost_per_conversion per complete week from weekly sums; week-over-week % changes; range of the weeks before the latest week.
  <details><summary>Query</summary>

```sql
SELECT sum(impressions) AS impressions, sum(clicks) AS clicks, sum(cost) AS cost, sum(conversions) AS conversions, sum(conversions_value) AS conversions_value, count(*) AS n_rows, count(DISTINCT date) AS n_days, list(row_id ORDER BY row_id) AS row_ids , sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share END) AS eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_budget_lost_impression_share END) AS budget_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_rank_lost_impression_share END) AS rank_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions END) AS share_impressions FROM ads_campaign_daily WHERE date BETWEEN '2026-10-12' AND '2026-10-18' AND upper(campaign_type) = upper('SEARCH')
-- +1 more query of the same form (other period / group); all SQL: GET /sessions/tr-acme-01/evidence/E5?client_id=<client>
```
</details>
- **[E1]** `ads_campaign_metrics` (data) · params `{"client_id": "acme", "group_by": "campaign", "campaign_type": "SEARCH", "via": "investigate_metric_change"}`
  - Filters: ads_campaign_daily; A = 2026-11-23 to 2026-11-29, B = 2026-11-30 to 2026-12-06; campaign_type = SEARCH
  - Source ads_campaign_daily.row_id: acme-adscamp-000337..000342, acme-adscamp-000345..000350, acme-adscamp-000353..000358, acme-adscamp-000361..000366, acme-adscamp-000369..000374, acme-adscamp-000377..000382 (+8 more ranges) — 84 IDs
  - Calculation: Sums per group and period in SQL; ratios computed in Python Decimal from the sums (cost/conversions, cost/clicks, conversions/clicks, clicks/impressions); impression share = impressions / eligible impressions.
  <details><summary>Query</summary>

```sql
SELECT "campaign_name", sum(impressions) AS impressions, sum(clicks) AS clicks, sum(cost) AS cost, sum(conversions) AS conversions, sum(conversions_value) AS conversions_value, count(*) AS n_rows, count(DISTINCT date) AS n_days, list(row_id ORDER BY row_id) AS row_ids , sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share END) AS eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_budget_lost_impression_share END) AS budget_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_rank_lost_impression_share END) AS rank_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions END) AS share_impressions FROM ads_campaign_daily WHERE date BETWEEN '2026-11-23' AND '2026-11-29' AND upper(campaign_type) = upper('SEARCH') GROUP BY "campaign_name" ORDER BY "campaign_name"
-- +1 more query of the same form (other period / group); all SQL: GET /sessions/tr-acme-01/evidence/E1?client_id=<client>
```
</details>
- **[E14]** `attribute_causes` (data) · params `{"client_id": "acme", "decomposition_evidence_id": "E2", "change_event_ids": ["acme-chg-0010", "acme-chg-0011", "acme-chg-0012"]}`
  - Filters: cells of E2 (ads_campaign_daily; A = 2026-11-23 to 2026-11-29, B = 2026-11-30 to 2026-12-06; segment_by = campaign; campaign_type = SEARCH)
  - Source ads_campaign_daily.row_id: acme-adscamp-000337..000342, acme-adscamp-000345..000350, acme-adscamp-000353..000358, acme-adscamp-000361..000366, acme-adscamp-000369..000374, acme-adscamp-000377..000382 (+8 more ranges) — 84 IDs
  - Calculation: ASSUMPTION: each kind of change acts through fixed parts of its campaign's contribution (bidding: click volume, CPC, conversion rate; budget: click volume; keyword: click volume; status: click volume, CPC, conversion rate; landing_page: conversion rate; ad: conversion rate; tracking: conversion rate; uncategorised: click volume, CPC, conversion rate; tracking on every campaign). Under that assumption, contribution = sum of those cells of the exact midpoint split, and not explained = total change minus all attributed cells, so the rows add up to the total. Cells claimed by two changes are shown as shared; a cell that moved against the overall change is never credited. Second estimate: for a conversion-tracking change, measured from the data as the change in the metric if Google Ads conversions had moved like GA4 Google Ads-paid key events (GA4 does not see Ads counting changes); for other changes, only that change's cells put back to period A (same assumption, different arithmetic). Second estimates do not add up. Week B is not split into days before and after each change.
- **[E2]** `decompose_metric_change` (data) · params `{"client_id": "acme", "metric": "cost_per_conversion", "campaign_type": "SEARCH", "via": "investigate_metric_change", "segment_by": "campaign"}`
  - Filters: ads_campaign_daily; A = 2026-11-23 to 2026-11-29, B = 2026-11-30 to 2026-12-06; segment_by = campaign; campaign_type = SEARCH
  - Source ads_campaign_daily.row_id: acme-adscamp-000337..000342, acme-adscamp-000345..000350, acme-adscamp-000353..000358, acme-adscamp-000361..000366, acme-adscamp-000369..000374, acme-adscamp-000377..000382 (+8 more ranges) — 84 IDs
  - Calculation: cost_per_conversion = sum(cost) / sum(conversions). Contribution of segment s = dcost_s x (1/conversions_A + 1/conversions_B)/2 - dconversions_s x (cost_A + cost_B) / (2 x conversions_A x conversions_B), times 1. This is an exact identity: contributions sum to the total change; only display rounding remains. Factor split per segment (midpoint weights, also exact): cost = clicks x CPC and conversions = clicks x conversion rate, giving click-volume, CPC and conversion-rate effects.
  <details><summary>Query</summary>

```sql
SELECT "campaign_name", sum(impressions) AS impressions, sum(clicks) AS clicks, sum(cost) AS cost, sum(conversions) AS conversions, sum(conversions_value) AS conversions_value, count(*) AS n_rows, count(DISTINCT date) AS n_days, list(row_id ORDER BY row_id) AS row_ids , sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share END) AS eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_budget_lost_impression_share END) AS budget_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_rank_lost_impression_share END) AS rank_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions END) AS share_impressions FROM ads_campaign_daily WHERE date BETWEEN '2026-11-23' AND '2026-11-29' AND upper(campaign_type) = upper('SEARCH') GROUP BY "campaign_name" ORDER BY "campaign_name"
-- +1 more query of the same form (other period / group); all SQL: GET /sessions/tr-acme-01/evidence/E2?client_id=<client>
```
</details>
- **[E7]** `change_event_impact` (data) · params `{"client_id": "acme", "change_event_id": "acme-chg-0010", "via": "investigate_metric_change"}`
  - Filters: ads_campaign_daily; event acme-chg-0010 on 2026-12-01 (2026-12-01 09:05 EST); before = 2026-11-24 to 2026-11-30 (7 days), after = 2026-12-02 to 2026-12-06 (5 days); event day excluded as partial; volumes are per-day averages
  - Source ads_campaign_daily.row_id: acme-adscamp-000345..000350, acme-adscamp-000353..000358, acme-adscamp-000361..000366, acme-adscamp-000369..000374, acme-adscamp-000377..000382, acme-adscamp-000385..000390 (+6 more ranges) — 72 IDs
  - Source ads_change_history.change_event_id: acme-chg-0010, acme-chg-0012 — 2 IDs
  - Calculation: Daily averages for volumes (sum / days); ratios from period sums; % change after vs before; difference between the changed campaign's % change and the control's % change.
  <details><summary>Query</summary>

```sql
SELECT sum(impressions) AS impressions, sum(clicks) AS clicks, sum(cost) AS cost, sum(conversions) AS conversions, sum(conversions_value) AS conversions_value, count(*) AS n_rows, count(DISTINCT date) AS n_days, list(row_id ORDER BY row_id) AS row_ids , sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share END) AS eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_budget_lost_impression_share END) AS budget_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_rank_lost_impression_share END) AS rank_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions END) AS share_impressions FROM ads_campaign_daily WHERE date BETWEEN '2026-11-24' AND '2026-11-30' AND campaign_name = 'Search - Generic'
-- +3 more queries of the same form (other period / group); all SQL: GET /sessions/tr-acme-01/evidence/E7?client_id=<client>
```
</details>
- **[E8]** `change_event_impact` (data) · params `{"client_id": "acme", "change_event_id": "acme-chg-0011", "via": "investigate_metric_change"}`
  - Filters: ads_campaign_daily; event acme-chg-0011 on 2026-12-02 (2026-12-02 04:30 EST); before = 2026-11-25 to 2026-12-01 (7 days), after = 2026-12-03 to 2026-12-06 (4 days); event day excluded as partial; volumes are per-day averages
  - Source ads_campaign_daily.row_id: acme-adscamp-000353..000358, acme-adscamp-000361..000366, acme-adscamp-000369..000374, acme-adscamp-000377..000382, acme-adscamp-000385..000390, acme-adscamp-000393..000398 (+5 more ranges) — 66 IDs
  - Source ads_change_history.change_event_id: acme-chg-0009, acme-chg-0011 — 2 IDs
  - Calculation: Daily averages for volumes (sum / days); ratios from period sums; % change after vs before; difference between the changed campaign's % change and the control's % change.
  <details><summary>Query</summary>

```sql
SELECT sum(impressions) AS impressions, sum(clicks) AS clicks, sum(cost) AS cost, sum(conversions) AS conversions, sum(conversions_value) AS conversions_value, count(*) AS n_rows, count(DISTINCT date) AS n_days, list(row_id ORDER BY row_id) AS row_ids , sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share END) AS eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_budget_lost_impression_share END) AS budget_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_rank_lost_impression_share END) AS rank_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions END) AS share_impressions FROM ads_campaign_daily WHERE date BETWEEN '2026-11-25' AND '2026-12-01' AND campaign_name = 'Search - Brand'
-- +3 more queries of the same form (other period / group); all SQL: GET /sessions/tr-acme-01/evidence/E8?client_id=<client>
```
</details>

**Figures used** (each computed by the tool named in its evidence record)

| Figure | Value | What it is | Evidence |
|---|---|---|---|
| F629 | -19.3% | Google Ads · all campaigns · conversions · % change | E12 |
| F637 | -18.7% | GA4 · google_ads_paid (google / cpc) · key_event_conversions · % change | E12 |
| F285 | 6.8% | cost_per_conversion · largest absolute WoW % change before latest week | E5 |
| F75 | $0.50 | Search - Brand · cpc · A | E1 |
| F76 | $0.49 | Search - Brand · cpc · B | E1 |
| F46 | $1.21 | Search - Generic · cpc · A | E1 |
| F47 | $1.42 | Search - Generic · cpc · B | E1 |
| F649 | +5.3% | GA4 · non_paid · organic_search · key_event_conversions · % change | E12 |
| F785 | +$0.81 | not explained by any listed change · contribution | E14 |
| F786 | 17% | not explained by any listed change · share of the change | E14 |
| F119 | +$4.84 | cost_per_conversion · total change A→B | E2 |


_Verification: 11 figures and 6 citations checked against tool output; every figure above was printed from a tool result. The verifier rejected 1 earlier draft(s): causes[0].evidence: web evidence [W2] belongs in public_context only. | causes[1].evidence: web evidence [W1] belongs in public_context only._


---

## Turn 4 (completed, model claude-sonnet-5-5, 1 LLM calls, $0.0409)

**Account manager:** Draft the explanation for this week's client report.

**Agent progress (streamed):**

- _Working on it (model claude-sonnet-5-5; 18 earlier messages in context)._
- _Thinking (model step 1)…_
- verification attempt 1: **passed** (48 figures, 12 citations)

**Agent answer:**

## Search cost per conversion rose from **$12.94** to **$17.79** (**+37.4%**) in the week of 2026-11-30 to 2026-12-06, well outside normal weekly movement. Two account changes made that week explain most of it: the Search - Generic bidding switch and the Search - Brand budget cut. [E1]

_Client: Acme Outdoor Co (acme) · Google Ads 123-456-7890 · GA4 properties/410001 · currency USD_

The rise is real. The seven earlier weeks ran between **$12.94** and **$13.88**, with a mean of **$13.38**. Last week was **+33.0%** above that mean. The comparison week was the lowest of the period, so the week-over-week figure is slightly exaggerated [E5]. _(E5: complete weeks 2026-10-12 to 2026-12-06)_

By campaign (2026-11-30 to 2026-12-06 vs 2026-11-23 to 2026-11-29), Search - Generic contributed **+$2.60** (**53.7%**) and Search - Brand **+$2.16** (**44.5%**) of the **+$4.84** rise. Competitor contributed **+$0.09** [E2].

Search - Generic bidding was switched on Tuesday 2026-12-01 (acme-chg-0010) from TARGET_CPA (target 30.00) to MAXIMIZE_CLICKS. Generic cost per conversion went from **$35.77** to **$60.96** between 2026-11-24 to 2026-11-30 and 2026-12-02 to 2026-12-06, with CPC up from **$1.20** to **$1.48**. By the by-cause attribution this accounts for about **+$2.39** (**49%**) of the change, with a second estimate of **56%** [E7][E14]. _(E7: before 2026-11-24 to 2026-11-30 vs after 2026-12-02 to 2026-12-06 (around acme-chg-0010))_

Search - Brand's daily budget was cut on Wednesday 2026-12-02 (acme-chg-0011) from **$300.00** to **$220.00**. Brand budget-lost impression share went from **3.0%** to **25.1%** and clicks per day fell **-29.0%**, while Brand's own cost per conversion barely moved (**$4.79** to **$5.11**). Fewer of the cheapest conversions raised the blended average. This accounts for about **+$1.44** (**30%**), with a second estimate of **35%** [E8][E14]. [E6] _(E8: before 2026-11-25 to 2026-12-01 vs after 2026-12-03 to 2026-12-06 (around acme-chg-0011))_

**+$0.21** (**4%**) is shared between the bidding change and the negative keyword 'free' added to Generic on Friday 2026-12-04 (acme-chg-0012), and cannot be split. **+$0.81** (**17%**) is not explained by any logged change [E14].

Ads and GA4 agree: Google Ads conversions fell **-19.3%** and GA4 google / cpc key events fell **-18.7%** [E12]. Organic search rose **+5.3%**, so demand does not look weaker. The drop in GA4 paid conversion rate was similar across all landing pages [E13]. The public sources checked show no Google Ads incident. The Black Friday / Cyber Monday period overlaps the weeks but the client data cannot show whether it contributed [E12].

### Suspected causes

| Suspected cause | Label | Contribution | Evidence |
|---|---|---|---|
| acme-chg-0010: Search - Generic bidding changed from TARGET_CPA to MAXIMIZE_CLICKS | **Supported** | About **+$2.39**, roughly **49%** of the **+$4.84** change (2026-11-30 to 2026-12-06 vs 2026-11-23 to 2026-11-29). Second estimate: **56%**. | E7, E14, E2 |
| acme-chg-0011: Search - Brand daily budget cut | **Supported** | About **+$1.44**, roughly **30%** of the change. Second estimate: **35%**. | E8, E10, E14, E2 |
| acme-chg-0012: negative keyword 'free' added to Search - Generic | **Cannot be determined** | Shared with the bidding change: **+$0.21** (**4%**). | E9, E14 |
| Black Friday / Cyber Monday seasonality | **Cannot be determined** | Cannot be quantified. The part not attributed to any logged change is **+$0.81** (**17%**) [E14]. | E1, E7, E14 |
| Google Ads outage, Brand ad copy changes (acme-chg-0008, acme-chg-0009), and the 2026-10-20 attribution model change (acme-chg-0002) | **Ruled out** | None. | E5, E6, E10, E11, E12 |

- **Supported — acme-chg-0010: Search - Generic bidding changed from TARGET_CPA to MAXIMIZE_CLICKS:** The change lines up with the Generic shift, which appears in CPC and conversion rate. Generic cost per conversion went from **$35.77** to **$60.96** in the before/after window and rose **+50.6 pp** more than the control. The control includes Brand, so it is imperfect [E7]. _(E7: before 2026-11-24 to 2026-11-30 vs after 2026-12-02 to 2026-12-06 (around acme-chg-0010))_
- **Supported — acme-chg-0011: Search - Brand daily budget cut:** Brand budget-lost impression share went from **3.0%** to **25.1%** and Brand clicks fell **-29.0%** per day, against a control flat on clicks. Brand's own cost per conversion barely moved [E8]. The earlier Brand ad copy change (acme-chg-0009) shows no adverse effect [E10]. _(E8: before 2026-11-25 to 2026-12-01 vs after 2026-12-03 to 2026-12-06 (around acme-chg-0011))_
- **Cannot be determined — acme-chg-0012: negative keyword 'free' added to Search - Generic:** Only two days of data follow the change and they overlap the bidding effect. Its only attributed share is shared with acme-chg-0010 [E9][E14].
- **Cannot be determined — Black Friday / Cyber Monday seasonality:** The sale period overlaps the compared weeks, but the client data cannot separate it from the account changes. Brand CPC was flat (**$0.50** to **$0.49**). Prior-year data and daily CPC by campaign would be needed to test it [E1][E7].
- **Ruled out — Google Ads outage, Brand ad copy changes (acme-chg-0008, acme-chg-0009), and the 2026-10-20 attribution model change (acme-chg-0002):** Ads and GA4 conversions moved together with a stable daily ratio, so no tracking or platform failure shows in the client data [E12]. After the Brand ad copy changes, Brand cost per conversion went from **$5.08** to **$4.90** and from **$5.05** to **$5.08**, with no adverse effect [E10][E11]. The attribution model change was five weeks before the compared weeks, and weekly cost per conversion stayed within a narrow range afterwards [E5][E6]. _(E10: before 2026-11-18 to 2026-11-24 vs after 2026-11-26 to 2026-12-02 (around acme-chg-0009); E11: before 2026-11-10 to 2026-11-16 vs after 2026-11-18 to 2026-11-24 (around acme-chg-0008))_

### How the change breaks down

**Change in cost_per_conversion by cause (from E2)**

| cause | assumed to act through | contribution | share of change | second estimate |
|---|---|---|---|---|
| acme-chg-0010 (bidding, Search - Generic) | Search - Generic · conversion rate, Search - Generic · CPC | +$2.39 | 49% | 56% |
| Shared by acme-chg-0010 + acme-chg-0012 (cannot be split) | Search - Generic · click volume | +$0.21 | 4% | 5% |
| acme-chg-0011 (budget, Search - Brand) | Search - Brand · click volume | +$1.44 | 30% | 35% |
| Not explained by any listed change | everything else | +$0.81 | 17% |  |
| Rounding remainder (display only) |  | -$0.01 |  |  |
| TOTAL CHANGE |  | +$4.84 | 100% |  |

_[E14] ASSUMPTION: each kind of change acts through fixed parts of its campaign's contribution (bidding: click volume, CPC, conversion rate; budget: click volume; keyword: click volume; status: click volume, CPC, conversion rate; landing_page: conversion rate; ad: conversion rate; tracking: conversion rate; uncategorised: click volume, CPC, conversion rate; tracking on every campaign). Under that assumption, contribution = sum of those cells of the exact midpoint split, and not explained = total change minus all attributed cells, so the rows add up to the total. Cells claimed by two changes are shown as shared; a cell that moved against the overall change is never credited. Second estimate: for a conversion-tracking change, measured from the data as the change in the metric if Google Ads conversions had moved like GA4 Google Ads-paid key events (GA4 does not see Ads counting changes); for other changes, only that change's cells put back to period A (same assumption, different arithmetic). Second estimates do not add up. Week B is not split into days before and after each change._

**Contribution to the change in cost_per_conversion by campaign**

| segment | cost A | cost B | conversions A | conversions B | contribution | share of change |
|---|---|---|---|---|---|---|
| Search - Generic | $3,333.62 | $4,065.83 | 92.02 | 74.68 | +$2.60 | 53.7% |
| Search - Brand | $1,595.25 | $1,319.64 | 331.43 | 258.47 | +$2.16 | 44.5% |
| Search - Competitor | $675.95 | $703.52 | 9.59 | 9.19 | +$0.09 | 1.8% |
| Rounding remainder (display only) |  |  |  |  | -$0.01 |  |
| TOTAL CHANGE |  |  |  |  | +$4.84 | 100.0% |

**Factor split of each segment's contribution to cost_per_conversion**

| segment | click volume effect | CPC effect | conversion-rate effect | total |
|---|---|---|---|---|
| Search - Generic | +$0.21 | +$1.59 | +$0.79 | +$2.60 |
| Search - Brand | +$1.44 | -$0.02 | +$0.74 | +$2.16 |
| Search - Competitor | -$0.02 | +$0.10 | +$0.01 | +$0.09 |

_[E2] cost_per_conversion = sum(cost) / sum(conversions). Contribution of segment s = dcost_s x (1/conversions_A + 1/conversions_B)/2 - dconversions_s x (cost_A + cost_B) / (2 x conversions_A x conversions_B), times 1. This is an exact identity: contributions sum to the total change; only display rounding remains. Factor split per segment (midpoint weights, also exact): cost = clicks x CPC and conversions = clicks x conversion rate, giving click-volume, CPC and conversion-rate effects._

### Gaps, assumptions and data-quality flags

- The by-cause shares assume bidding acts through CPC and conversion rate and budget acts through click volume. Treat them as approximate; second-method shares are given alongside [E14].
- The before/after controls (other Search campaigns) were themselves changed that week, so each control is partly contaminated [E7][E8].
- Flag: acme-chg-0002 changed conversion tracking (attribution model) on 2026-10-20, so weeks before and after it are not strictly like-for-like [E6].
- Flag: overlapping changes in Generic (acme-chg-0010 and acme-chg-0012) and in Brand (acme-chg-0009 and acme-chg-0011) [E7][E8][E9][E10].
- Flag: the comparison week was the lowest of the previous seven weeks, which exaggerates the week-over-week change [E5].
- There is no prior-year data or daily CPC by campaign, so a seasonal effect cannot be tested [E5][E14].
- No logged change explains the unexplained remainder or the slip in Brand's conversion rate from **10.3%** to **9.7%** [E2][E14]. [E1]
- `COMPARISON_WEEK_EXTREME` (info, raised by code in [E5]): The comparison week (week before last) had the lowest cost_per_conversion of the previous 7 weeks, which exaggerates a week-over-week change; also compare with the mean.
- `TRACKING_CHANGE_EARLIER` (high, raised by code in [E6]): acme-chg-0002 changed conversion tracking (ATTRIBUTION_MODEL: LAST_CLICK → DATA_DRIVEN) on 2026-10-20 11:20 EDT: outside the compared weeks but inside the weekly trend, so weeks before and after it are not like-for-like.
- `OVERLAPPING_CHANGES` (high, raised by code in [E7]): Other changes in the same window may confound acme-chg-0010: acme-chg-0012 (keyword, Search - Generic, 2026-12-04 05:15 EST)
- `OVERLAPPING_CHANGES` (high, raised by code in [E8]): Other changes in the same window may confound acme-chg-0011: acme-chg-0009 (ad, Brand RSA #3, 2026-11-25 06:02 EST)
- `OVERLAPPING_CHANGES` (high, raised by code in [E9]): Other changes in the same window may confound acme-chg-0012: acme-chg-0010 (bidding, Search - Generic, 2026-12-01 09:05 EST)
- `OVERLAPPING_CHANGES` (high, raised by code in [E10]): Other changes in the same window may confound acme-chg-0009: acme-chg-0011 (budget, Search - Brand, 2026-12-02 04:30 EST)
- `NON_PAID_MIX` (info, raised by code in [E12]): The change in non-paid GA4 key events is driven mainly by email (95.9% of the non-paid change). Organic search, the best proxy for underlying demand, changed +5.3%. Do not read the non-paid total as a demand signal; name the channel.
- `GA4_NO_CAMPAIGN_DIMENSION` (info, raised by code in [E12]): GA4 data has no campaign dimension: SEARCH campaigns cannot be isolated in GA4, so GA4 google / cpc is compared with all Google Ads campaigns.

### What to tell the client

> Last week the cost per conversion on our Search campaigns rose from **$12.94** to **$17.79**, well above the normal range of recent weeks. Two account changes made that week account for most of the rise. First, we switched Search - Generic from a cost-per-conversion target to maximising clicks. Clicks became pricier and fewer converted, so Generic's cost per conversion went from **$36.23** to **$54.44**. By our estimate this explains about **49%** of the increase. Second, the Search - Brand daily budget was lowered from **$300.00** to **$220.00**. Brand conversions are our cheapest, so buying fewer of them pushed the blended average up, even though Brand's own cost per conversion barely changed. This explains about **30%**. A smaller part, **17%**, is not explained by any change we can identify, and we will keep monitoring it. Conversion tracking is consistent between Google Ads and GA4, organic search demand did not fall, and we found no Google Ads platform problem. We recommend reviewing whether Generic should return to a conversion target and whether the Brand budget should be restored.

### Public context (web search — not the client's data)

- Google Ads status dashboards and third-party trackers list no incidents or outages for the period. — _Relevant only as a check supporting that no platform outage occurred. It is not evidence for any cause._ [W2] </go/v1/Ac1SuclEHixUax3byAGjHPmCRul3SbgTpSiwUFsrgM-GGEjWacaj8jaEv-ffwdI_s92qMpmuIXqibIff5byhtgzENi_WhZL1w_duFpEo5_Y8Ic7w1N3ZHIiGiqX57h7bUw06WnE8_N6pa66Zdsx4cL7_APBovaZttrQwricFWgyYoO0BQ5WQIf0WECjLwLeLfCkNF2-nvnyvvQs> </go/v1/Ac1SuclEHixUax3byAGjHPmCRul3SbgTpSiwUFsrga49PFUsAcjSx4PEsuFg31soWhfGxb5MV6zRAE5sU68A-IA3W3NjGHHt20bPNIudXz1_KpL83BPaNw_Etp7lYTuezRECfi3Nw--2XcuDLbfF2P5VEDFd_F92HAQVbwb0_iDRYyrvMqQxbtGncK4DhZcXonvpN2OAITFYmYd8fQs> </go/v1/Ac1SuclEHixUax3byAGjHPmCRul3SbgTpSiwUFsrgkXeJ93L0cID7qvyjkcaFk-f--04AFBtJbbt9-FHPE-NVcYFGMqnzAgr98FwzYq5NrtoaKU2gLMVrpvVS89rmPS3h3_Os1AYbpZNJyBqAkKF-Fbq0o8N63AvJ-oZXSKdudN-WVjx7ZZ2kl7O6qAdBqrp9FCXdexADcZjbNHjP767dT-ZCQ>
- Industry sources place the Black Friday and Cyber Monday sales period around the compared weeks and report higher ad costs on some platforms. — _General context, mostly about social platforms. It is not evidence of an effect on this client, whose data neither confirms nor excludes one._ [W1] </go/v1/AQXgtT5fr-Erax3byAGwCGcVkojvvNKtXgDFWEblgMHXFmEpRrefBTVQKo_8E8xXvtuTtfv-KHizziXnsyutrNuFGbyORxNTFkaO28x8ogyJymaNZJMtHdhnfRRdG67h39QSOztqxnuBHgT5ameAyVqp3pmEeNYjHzL2EAPQBazTxj8Bx5r7AF4PgoX0D0spRKRd0c8vcM2FJV4VIuZaDg> </go/v1/AQXgtT5fr-Erax3byAGwCGcVkojvvNKtXgDFWEblgUBP-v6GtjD9aVYhNrGO-2CCrbsLmGpnRSEghDzPCBMYziU6iJLdtdGFMYvO-oQ3hfgpiJVDiKXD915B_TM_bNc6dbiC2EFqSgaJXEbQVIjX-dnh3HZ0NXBusW6BqhcOAtVsyY3G0f_7BtIz9SV-wsg-ATaH07P7D20knaHQ-s04ucZ5vsH57Uhf2yoAiEkSRm6nnkP_ogY> </go/v1/AQXgtT5fr-Erax3byAGwCGcVkojvvNKtXgDFWEblgkO4xN-5IsG67ukQeF5IE5XR9sfHMPSqmcpZTneuXEfa9wedtu-4gV4nSdDRcMp39pjHGhB_GHKkBG7umTQuUTSM4M10EiXCcM_uh7oyNRsFQV8nkFkPgKiLQILFOomMm5GITehnFfQHDHGNoC5TZokAPbgYazViZgVj3D8vMOIAgg8vtlJYo--DcGnlfbritbKtpWZx-GsqEIbRdoiHCFhTIFoLB_55-mRGrtvuP99PTLnuo9HWHq4M>

_Comparison periods: current period B = 2026-11-30 to 2026-12-06, compared with A = 2026-11-23 to 2026-11-29._

### Sources

- **[E1]** `ads_campaign_metrics` (data) · params `{"client_id": "acme", "group_by": "campaign", "campaign_type": "SEARCH", "via": "investigate_metric_change"}`
  - Filters: ads_campaign_daily; A = 2026-11-23 to 2026-11-29, B = 2026-11-30 to 2026-12-06; campaign_type = SEARCH
  - Source ads_campaign_daily.row_id: acme-adscamp-000337..000342, acme-adscamp-000345..000350, acme-adscamp-000353..000358, acme-adscamp-000361..000366, acme-adscamp-000369..000374, acme-adscamp-000377..000382 (+8 more ranges) — 84 IDs
  - Calculation: Sums per group and period in SQL; ratios computed in Python Decimal from the sums (cost/conversions, cost/clicks, conversions/clicks, clicks/impressions); impression share = impressions / eligible impressions.
  <details><summary>Query</summary>

```sql
SELECT "campaign_name", sum(impressions) AS impressions, sum(clicks) AS clicks, sum(cost) AS cost, sum(conversions) AS conversions, sum(conversions_value) AS conversions_value, count(*) AS n_rows, count(DISTINCT date) AS n_days, list(row_id ORDER BY row_id) AS row_ids , sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share END) AS eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_budget_lost_impression_share END) AS budget_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_rank_lost_impression_share END) AS rank_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions END) AS share_impressions FROM ads_campaign_daily WHERE date BETWEEN '2026-11-23' AND '2026-11-29' AND upper(campaign_type) = upper('SEARCH') GROUP BY "campaign_name" ORDER BY "campaign_name"
-- +1 more query of the same form (other period / group); all SQL: GET /sessions/tr-acme-01/evidence/E1?client_id=<client>
```
</details>
- **[E5]** `weekly_trend` (data) · params `{"client_id": "acme", "metric": "cost_per_conversion", "campaign_type": "SEARCH", "via": "investigate_metric_change"}`
  - Filters: ads_campaign_daily; complete Mon-Sun weeks 2026-10-12 to 2026-12-06; campaign_type = SEARCH
  - Source ads_campaign_daily.row_id: acme-adscamp-000001..000006, acme-adscamp-000009..000014, acme-adscamp-000017..000022, acme-adscamp-000025..000030, acme-adscamp-000033..000038, acme-adscamp-000041..000046 (+50 more ranges) — 336 IDs
  - Calculation: cost_per_conversion per complete week from weekly sums; week-over-week % changes; range of the weeks before the latest week.
  <details><summary>Query</summary>

```sql
SELECT sum(impressions) AS impressions, sum(clicks) AS clicks, sum(cost) AS cost, sum(conversions) AS conversions, sum(conversions_value) AS conversions_value, count(*) AS n_rows, count(DISTINCT date) AS n_days, list(row_id ORDER BY row_id) AS row_ids , sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share END) AS eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_budget_lost_impression_share END) AS budget_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_rank_lost_impression_share END) AS rank_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions END) AS share_impressions FROM ads_campaign_daily WHERE date BETWEEN '2026-10-12' AND '2026-10-18' AND upper(campaign_type) = upper('SEARCH')
-- +1 more query of the same form (other period / group); all SQL: GET /sessions/tr-acme-01/evidence/E5?client_id=<client>
```
</details>
- **[E2]** `decompose_metric_change` (data) · params `{"client_id": "acme", "metric": "cost_per_conversion", "campaign_type": "SEARCH", "via": "investigate_metric_change", "segment_by": "campaign"}`
  - Filters: ads_campaign_daily; A = 2026-11-23 to 2026-11-29, B = 2026-11-30 to 2026-12-06; segment_by = campaign; campaign_type = SEARCH
  - Source ads_campaign_daily.row_id: acme-adscamp-000337..000342, acme-adscamp-000345..000350, acme-adscamp-000353..000358, acme-adscamp-000361..000366, acme-adscamp-000369..000374, acme-adscamp-000377..000382 (+8 more ranges) — 84 IDs
  - Calculation: cost_per_conversion = sum(cost) / sum(conversions). Contribution of segment s = dcost_s x (1/conversions_A + 1/conversions_B)/2 - dconversions_s x (cost_A + cost_B) / (2 x conversions_A x conversions_B), times 1. This is an exact identity: contributions sum to the total change; only display rounding remains. Factor split per segment (midpoint weights, also exact): cost = clicks x CPC and conversions = clicks x conversion rate, giving click-volume, CPC and conversion-rate effects.
  <details><summary>Query</summary>

```sql
SELECT "campaign_name", sum(impressions) AS impressions, sum(clicks) AS clicks, sum(cost) AS cost, sum(conversions) AS conversions, sum(conversions_value) AS conversions_value, count(*) AS n_rows, count(DISTINCT date) AS n_days, list(row_id ORDER BY row_id) AS row_ids , sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share END) AS eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_budget_lost_impression_share END) AS budget_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_rank_lost_impression_share END) AS rank_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions END) AS share_impressions FROM ads_campaign_daily WHERE date BETWEEN '2026-11-23' AND '2026-11-29' AND upper(campaign_type) = upper('SEARCH') GROUP BY "campaign_name" ORDER BY "campaign_name"
-- +1 more query of the same form (other period / group); all SQL: GET /sessions/tr-acme-01/evidence/E2?client_id=<client>
```
</details>
- **[E7]** `change_event_impact` (data) · params `{"client_id": "acme", "change_event_id": "acme-chg-0010", "via": "investigate_metric_change"}`
  - Filters: ads_campaign_daily; event acme-chg-0010 on 2026-12-01 (2026-12-01 09:05 EST); before = 2026-11-24 to 2026-11-30 (7 days), after = 2026-12-02 to 2026-12-06 (5 days); event day excluded as partial; volumes are per-day averages
  - Source ads_campaign_daily.row_id: acme-adscamp-000345..000350, acme-adscamp-000353..000358, acme-adscamp-000361..000366, acme-adscamp-000369..000374, acme-adscamp-000377..000382, acme-adscamp-000385..000390 (+6 more ranges) — 72 IDs
  - Source ads_change_history.change_event_id: acme-chg-0010, acme-chg-0012 — 2 IDs
  - Calculation: Daily averages for volumes (sum / days); ratios from period sums; % change after vs before; difference between the changed campaign's % change and the control's % change.
  <details><summary>Query</summary>

```sql
SELECT sum(impressions) AS impressions, sum(clicks) AS clicks, sum(cost) AS cost, sum(conversions) AS conversions, sum(conversions_value) AS conversions_value, count(*) AS n_rows, count(DISTINCT date) AS n_days, list(row_id ORDER BY row_id) AS row_ids , sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share END) AS eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_budget_lost_impression_share END) AS budget_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_rank_lost_impression_share END) AS rank_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions END) AS share_impressions FROM ads_campaign_daily WHERE date BETWEEN '2026-11-24' AND '2026-11-30' AND campaign_name = 'Search - Generic'
-- +3 more queries of the same form (other period / group); all SQL: GET /sessions/tr-acme-01/evidence/E7?client_id=<client>
```
</details>
- **[E14]** `attribute_causes` (data) · params `{"client_id": "acme", "decomposition_evidence_id": "E2", "change_event_ids": ["acme-chg-0010", "acme-chg-0011", "acme-chg-0012"]}`
  - Filters: cells of E2 (ads_campaign_daily; A = 2026-11-23 to 2026-11-29, B = 2026-11-30 to 2026-12-06; segment_by = campaign; campaign_type = SEARCH)
  - Source ads_campaign_daily.row_id: acme-adscamp-000337..000342, acme-adscamp-000345..000350, acme-adscamp-000353..000358, acme-adscamp-000361..000366, acme-adscamp-000369..000374, acme-adscamp-000377..000382 (+8 more ranges) — 84 IDs
  - Calculation: ASSUMPTION: each kind of change acts through fixed parts of its campaign's contribution (bidding: click volume, CPC, conversion rate; budget: click volume; keyword: click volume; status: click volume, CPC, conversion rate; landing_page: conversion rate; ad: conversion rate; tracking: conversion rate; uncategorised: click volume, CPC, conversion rate; tracking on every campaign). Under that assumption, contribution = sum of those cells of the exact midpoint split, and not explained = total change minus all attributed cells, so the rows add up to the total. Cells claimed by two changes are shown as shared; a cell that moved against the overall change is never credited. Second estimate: for a conversion-tracking change, measured from the data as the change in the metric if Google Ads conversions had moved like GA4 Google Ads-paid key events (GA4 does not see Ads counting changes); for other changes, only that change's cells put back to period A (same assumption, different arithmetic). Second estimates do not add up. Week B is not split into days before and after each change.
- **[E6]** `ads_change_history` (data) · params `{"client_id": "acme", "via": "investigate_metric_change"}`
  - Filters: ads_change_history; local dates 2026-11-16 to 2026-12-06 (America/New_York): the two periods plus one week before
  - Source ads_change_history.change_event_id: acme-chg-0002, acme-chg-0008..0012 — 6 IDs
  - Calculation: Category, campaign mapping, local time and weekday derived in Python; user emails withheld.
  <details><summary>Query</summary>

```sql
SELECT * FROM ads_change_history ORDER BY timestamp_utc, change_event_id
```
</details>
- **[E8]** `change_event_impact` (data) · params `{"client_id": "acme", "change_event_id": "acme-chg-0011", "via": "investigate_metric_change"}`
  - Filters: ads_campaign_daily; event acme-chg-0011 on 2026-12-02 (2026-12-02 04:30 EST); before = 2026-11-25 to 2026-12-01 (7 days), after = 2026-12-03 to 2026-12-06 (4 days); event day excluded as partial; volumes are per-day averages
  - Source ads_campaign_daily.row_id: acme-adscamp-000353..000358, acme-adscamp-000361..000366, acme-adscamp-000369..000374, acme-adscamp-000377..000382, acme-adscamp-000385..000390, acme-adscamp-000393..000398 (+5 more ranges) — 66 IDs
  - Source ads_change_history.change_event_id: acme-chg-0009, acme-chg-0011 — 2 IDs
  - Calculation: Daily averages for volumes (sum / days); ratios from period sums; % change after vs before; difference between the changed campaign's % change and the control's % change.
  <details><summary>Query</summary>

```sql
SELECT sum(impressions) AS impressions, sum(clicks) AS clicks, sum(cost) AS cost, sum(conversions) AS conversions, sum(conversions_value) AS conversions_value, count(*) AS n_rows, count(DISTINCT date) AS n_days, list(row_id ORDER BY row_id) AS row_ids , sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share END) AS eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_budget_lost_impression_share END) AS budget_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_rank_lost_impression_share END) AS rank_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions END) AS share_impressions FROM ads_campaign_daily WHERE date BETWEEN '2026-11-25' AND '2026-12-01' AND campaign_name = 'Search - Brand'
-- +3 more queries of the same form (other period / group); all SQL: GET /sessions/tr-acme-01/evidence/E8?client_id=<client>
```
</details>
- **[E12]** `ads_ga4_crosscheck` (data) · params `{"client_id": "acme", "via": "investigate_metric_change"}`
  - Filters: A = 2026-11-23 to 2026-11-29, B = 2026-11-30 to 2026-12-06; Google Ads conversions (all campaigns and SEARCH only) vs GA4 key events split by traffic class and non-paid channel (google_ads_paid = source 'google' with medium cpc/ppc/paid; other_paid = other paid mediums (e.g. bing/cpc, paid_social, display); non_paid = organic, (direct)/none, referral, email, social; anything else = unclassified; non_paid is split into channels organic_search (medium organic), direct, email, referral and other_non_paid). GA4 has no campaign dimension, so GA4 google / cpc is compared with ALL Google Ads campaigns.
  - Source ads_campaign_daily.row_id: acme-adscamp-000337..000448 — 112 IDs
  - Source ga4_source_medium.row_id: acme-ga4sm-000295..000392 — 98 IDs
  - Calculation: Period sums; % change A→B; gap = Ads % change minus GA4 google_ads_paid % change; daily ratio of Ads conversions to GA4 google_ads_paid key events.
  <details><summary>Query</summary>

```sql
SELECT sum(impressions) AS impressions, sum(clicks) AS clicks, sum(cost) AS cost, sum(conversions) AS conversions, sum(conversions_value) AS conversions_value, count(*) AS n_rows, count(DISTINCT date) AS n_days, list(row_id ORDER BY row_id) AS row_ids , sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share END) AS eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_budget_lost_impression_share END) AS budget_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_rank_lost_impression_share END) AS rank_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions END) AS share_impressions FROM ads_campaign_daily WHERE date BETWEEN '2026-11-23' AND '2026-11-29'
-- +21 more queries of the same form (other period / group); all SQL: GET /sessions/tr-acme-01/evidence/E12?client_id=<client>
```
</details>
- **[E10]** `change_event_impact` (data) · params `{"client_id": "acme", "change_event_id": "acme-chg-0009", "via": "investigate_metric_change"}`
  - Filters: ads_campaign_daily; event acme-chg-0009 on 2026-11-25 (2026-11-25 06:02 EST); before = 2026-11-18 to 2026-11-24 (7 days), after = 2026-11-26 to 2026-12-02 (7 days); event day excluded as partial; volumes are per-day averages
  - Source ads_campaign_daily.row_id: acme-adscamp-000297..000302, acme-adscamp-000305..000310, acme-adscamp-000313..000318, acme-adscamp-000321..000326, acme-adscamp-000329..000334, acme-adscamp-000337..000342 (+8 more ranges) — 84 IDs
  - Source ads_change_history.change_event_id: acme-chg-0009, acme-chg-0011 — 2 IDs
  - Calculation: Daily averages for volumes (sum / days); ratios from period sums; % change after vs before; difference between the changed campaign's % change and the control's % change.
  <details><summary>Query</summary>

```sql
SELECT sum(impressions) AS impressions, sum(clicks) AS clicks, sum(cost) AS cost, sum(conversions) AS conversions, sum(conversions_value) AS conversions_value, count(*) AS n_rows, count(DISTINCT date) AS n_days, list(row_id ORDER BY row_id) AS row_ids , sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share END) AS eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_budget_lost_impression_share END) AS budget_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_rank_lost_impression_share END) AS rank_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions END) AS share_impressions FROM ads_campaign_daily WHERE date BETWEEN '2026-11-18' AND '2026-11-24' AND campaign_name = 'Search - Brand'
-- +3 more queries of the same form (other period / group); all SQL: GET /sessions/tr-acme-01/evidence/E10?client_id=<client>
```
</details>
- **[E11]** `change_event_impact` (data) · params `{"client_id": "acme", "change_event_id": "acme-chg-0008", "via": "investigate_metric_change"}`
  - Filters: ads_campaign_daily; event acme-chg-0008 on 2026-11-17 (2026-11-17 03:22 EST); before = 2026-11-10 to 2026-11-16 (7 days), after = 2026-11-18 to 2026-11-24 (7 days); event day excluded as partial; volumes are per-day averages
  - Source ads_campaign_daily.row_id: acme-adscamp-000233..000238, acme-adscamp-000241..000246, acme-adscamp-000249..000254, acme-adscamp-000257..000262, acme-adscamp-000265..000270, acme-adscamp-000273..000278 (+8 more ranges) — 84 IDs
  - Source ads_change_history.change_event_id: acme-chg-0008 — 1 IDs
  - Calculation: Daily averages for volumes (sum / days); ratios from period sums; % change after vs before; difference between the changed campaign's % change and the control's % change.
  <details><summary>Query</summary>

```sql
SELECT sum(impressions) AS impressions, sum(clicks) AS clicks, sum(cost) AS cost, sum(conversions) AS conversions, sum(conversions_value) AS conversions_value, count(*) AS n_rows, count(DISTINCT date) AS n_days, list(row_id ORDER BY row_id) AS row_ids , sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share END) AS eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_budget_lost_impression_share END) AS budget_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_rank_lost_impression_share END) AS rank_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions END) AS share_impressions FROM ads_campaign_daily WHERE date BETWEEN '2026-11-10' AND '2026-11-16' AND campaign_name = 'Search - Brand'
-- +3 more queries of the same form (other period / group); all SQL: GET /sessions/tr-acme-01/evidence/E11?client_id=<client>
```
</details>
- **[E9]** `change_event_impact` (data) · params `{"client_id": "acme", "change_event_id": "acme-chg-0012", "via": "investigate_metric_change"}`
  - Filters: ads_campaign_daily; event acme-chg-0012 on 2026-12-04 (2026-12-04 05:15 EST); before = 2026-11-27 to 2026-12-03 (7 days), after = 2026-12-05 to 2026-12-06 (2 days); event day excluded as partial; volumes are per-day averages
  - Source ads_campaign_daily.row_id: acme-adscamp-000369..000374, acme-adscamp-000377..000382, acme-adscamp-000385..000390, acme-adscamp-000393..000398, acme-adscamp-000401..000406, acme-adscamp-000409..000414 (+3 more ranges) — 54 IDs
  - Source ads_change_history.change_event_id: acme-chg-0010, acme-chg-0012 — 2 IDs
  - Calculation: Daily averages for volumes (sum / days); ratios from period sums; % change after vs before; difference between the changed campaign's % change and the control's % change.
  <details><summary>Query</summary>

```sql
SELECT sum(impressions) AS impressions, sum(clicks) AS clicks, sum(cost) AS cost, sum(conversions) AS conversions, sum(conversions_value) AS conversions_value, count(*) AS n_rows, count(DISTINCT date) AS n_days, list(row_id ORDER BY row_id) AS row_ids , sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share END) AS eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_budget_lost_impression_share END) AS budget_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_rank_lost_impression_share END) AS rank_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions END) AS share_impressions FROM ads_campaign_daily WHERE date BETWEEN '2026-11-27' AND '2026-12-03' AND campaign_name = 'Search - Generic'
-- +3 more queries of the same form (other period / group); all SQL: GET /sessions/tr-acme-01/evidence/E9?client_id=<client>
```
</details>
- **[E13]** `ga4_landing_page_metrics` (data) · params `{"client_id": "acme", "traffic_classes": ["google_ads_paid"], "via": "investigate_metric_change"}`
  - Filters: ga4_landing_page; A = 2026-11-23 to 2026-11-29, B = 2026-11-30 to 2026-12-06; traffic_class in [google_ads_paid]; traffic classes: google_ads_paid = source 'google' with medium cpc/ppc/paid; other_paid = other paid mediums (e.g. bing/cpc, paid_social, display); non_paid = organic, (direct)/none, referral, email, social; anything else = unclassified; non_paid is split into channels organic_search (medium organic), direct, email, referral and other_non_paid
  - Source ga4_landing_page.row_id: acme-ga4lp-001303..001307, acme-ga4lp-001334..001338, acme-ga4lp-001365..001369, acme-ga4lp-001396..001400, acme-ga4lp-001427..001431, acme-ga4lp-001458..001462 (+8 more ranges) — 70 IDs
  - Calculation: Sums per group in SQL; conversion_rate = key_event_conversions / sessions; revenue_per_session = purchase_revenue / sessions (Python Decimal).
  <details><summary>Query</summary>

```sql
SELECT "landing_page", sum(sessions) AS sessions, sum(total_users) AS total_users, sum(engaged_sessions) AS engaged_sessions, sum(key_event_conversions) AS key_event_conversions, sum(purchase_revenue) AS purchase_revenue, count(*) AS n_rows, count(DISTINCT date) AS n_days, list(row_id ORDER BY row_id) AS row_ids FROM (SELECT *, session_source || ' / ' || session_medium AS source_medium, CASE WHEN lower(session_source) = 'google' AND lower(session_medium) IN ('cpc','ppc','paid','paidsearch','paid_search') THEN 'google_ads_paid' WHEN lower(session_medium) IN ('cpc', 'ppc', 'paid', 'paidsearch', 'paid_search', 'paid_social', 'paidsocial', 'display', 'cpm', 'cpv', 'cpa', 'banner', 'retargeting') THEN 'other_paid' WHEN lower(session_medium) IN ('organic', 'none', '(none)', 'referral', 'email', 'social', 'organic_social', 'sms', 'push', 'newsletter') THEN 'non_paid' ELSE 'unclassified' END AS traffic_class, CASE WHEN (CASE WHEN lower(session_source) = 'google' AND lower(session_medium) IN ('cpc','ppc','paid','paidsearch','paid_search') THEN 'google_ads_paid' WHEN lower(session_medium) IN ('cpc', 'ppc', 'paid', 'paidsearch', 'paid_search', 'paid_social', 'paidsocial', 'display', 'cpm', 'cpv', 'cpa', 'banner', 'retargeting') THEN 'other_paid' WHEN lower(session_medium) IN ('organic', 'none', '(none)', 'referral', 'email', 'social', 'organic_social', 'sms', 'push', 'newsletter') THEN 'non_paid' ELSE 'unclassified' END) <> 'non_paid' THEN (CASE WHEN lower(session_source) = 'google' AND lower(session_medium) IN ('cpc','ppc','paid','paidsearch','paid_search') THEN 'google_ads_paid' WHEN lower(session_medium) IN ('cpc', 'ppc', 'paid', 'paidsearch', 'paid_search', 'paid_social', 'paidsocial', 'display', 'cpm', 'cpv', 'cpa', 'banner', 'retargeting') THEN 'other_paid' WHEN lower(session_medium) IN ('organic', 'none', '(none)', 'referral', 'email', 'social', 'organic_social', 'sms', 'push', 'newsletter') THEN 'non_paid' ELSE 'unclassified' END) WHEN lower(session_medium) = 'organic' THEN 'organic_search' WHEN lower(session_medium) IN ('none', '(none)') OR lower(session_source) = '(direct)' THEN 'direct' WHEN lower(session_medium) IN ('email', 'newsletter') THEN 'email' WHEN lower(session_medium) = 'referral' THEN 'referral' ELSE 'other_non_paid' END AS channel FROM ga4_landing_page) t WHERE date BETWEEN '2026-11-23' AND '2026-11-29' AND traffic_class IN ('google_ads_paid') GROUP BY "landing_page" ORDER BY "landing_page"
-- +1 more query of the same form (other period / group); all SQL: GET /sessions/tr-acme-01/evidence/E13?client_id=<client>
```
</details>

**Figures used** (each computed by the tool named in its evidence record)

| Figure | Value | What it is | Evidence |
|---|---|---|---|
| F9 | $12.94 | TOTAL (filtered) · cost_per_conversion · A | E1 |
| F10 | $17.79 | TOTAL (filtered) · cost_per_conversion · B | E1 |
| F12 | +37.4% | TOTAL (filtered) · cost_per_conversion · % change | E1 |
| F281 | $12.94 | cost_per_conversion · lowest week before latest | E5 |
| F282 | $13.88 | cost_per_conversion · highest week before latest | E5 |
| F283 | $13.38 | cost_per_conversion · mean of weeks before latest | E5 |
| F284 | +33.0% | cost_per_conversion · latest week vs mean of earlier weeks (% change) | E5 |
| F121 | +$2.60 | Search - Generic · contribution to cost_per_conversion change | E2 |
| F122 | 53.7% | Search - Generic · share of cost_per_conversion change | E2 |
| F127 | +$2.16 | Search - Brand · contribution to cost_per_conversion change | E2 |
| F128 | 44.5% | Search - Brand · share of cost_per_conversion change | E2 |
| F119 | +$4.84 | cost_per_conversion · total change A→B | E2 |
| F133 | +$0.09 | Search - Competitor · contribution to cost_per_conversion change | E2 |
| F304 | $35.77 | Search - Generic (changed campaign) · cost_per_conversion · A | E7 |
| F305 | $60.96 | Search - Generic (changed campaign) · cost_per_conversion · B | E7 |
| F308 | $1.20 | Search - Generic (changed campaign) · cpc · A | E7 |
| F309 | $1.48 | Search - Generic (changed campaign) · cpc · B | E7 |
| F775 | +$2.39 | acme-chg-0010 (bidding, Search - Generic) · contribution to the change (attribute_causes) | E14 |
| F776 | 49% | acme-chg-0010 (bidding, Search - Generic) · share of the change (attribute_causes) | E14 |
| F774 | 56% | acme-chg-0010 (bidding, Search - Generic) · share of the change if only it is undone | E14 |
| F289 | $300.00 | acme-chg-0011 · DAILY_BUDGET · old value | E6 |
| F290 | $220.00 | acme-chg-0011 · DAILY_BUDGET · new value | E6 |
| F383 | 3.0% | Search - Brand (changed campaign) · search_budget_lost_impression_share · A | E8 |
| F384 | 25.1% | Search - Brand (changed campaign) · search_budget_lost_impression_share · B | E8 |
| F371 | -29.0% | Search - Brand (changed campaign) · clicks per day · % change | E8 |
| F372 | $4.79 | Search - Brand (changed campaign) · cost_per_conversion · A | E8 |
| F373 | $5.11 | Search - Brand (changed campaign) · cost_per_conversion · B | E8 |
| F783 | +$1.44 | acme-chg-0011 (budget, Search - Brand) · contribution to the change (attribute_causes) | E14 |
| F784 | 30% | acme-chg-0011 (budget, Search - Brand) · share of the change (attribute_causes) | E14 |
| F782 | 35% | acme-chg-0011 (budget, Search - Brand) · share of the change if only it is undone | E14 |
| F779 | +$0.21 | Shared by acme-chg-0010 + acme-chg-0012 (cannot be split) · contribution to the change (attribute_causes) | E14 |
| F780 | 4% | Shared by acme-chg-0010 + acme-chg-0012 (cannot be split) · share of the change (attribute_causes) | E14 |
| F785 | +$0.81 | not explained by any listed change · contribution | E14 |
| F786 | 17% | not explained by any listed change · share of the change | E14 |
| F629 | -19.3% | Google Ads · all campaigns · conversions · % change | E12 |
| F637 | -18.7% | GA4 · google_ads_paid (google / cpc) · key_event_conversions · % change | E12 |
| F649 | +5.3% | GA4 · non_paid · organic_search · key_event_conversions · % change | E12 |
| F353 | +50.6 pp | acme-chg-0010 · cost_per_conversion · changed campaign minus control | E7 |
| F75 | $0.50 | Search - Brand · cpc · A | E1 |
| F76 | $0.49 | Search - Brand · cpc · B | E1 |
| F506 | $5.08 | Search - Brand (changed campaign) · cost_per_conversion · A | E10 |
| F507 | $4.90 | Search - Brand (changed campaign) · cost_per_conversion · B | E10 |
| F572 | $5.05 | Search - Brand (changed campaign) · cost_per_conversion · A | E11 |
| F573 | $5.08 | Search - Brand (changed campaign) · cost_per_conversion · B | E11 |
| F79 | 10.3% | Search - Brand · conversion_rate · A | E1 |
| F80 | 9.7% | Search - Brand · conversion_rate · B | E1 |
| F38 | $36.23 | Search - Generic · cost_per_conversion · A | E1 |
| F39 | $54.44 | Search - Generic · cost_per_conversion · B | E1 |


_Verification: 48 figures and 12 citations checked against tool output; every figure above was printed from a tool result._

**Report draft saved:** `drafts/acme/2026-12-12-tr-acme-01-t-5082bfad0b.md` (status: needs reviewer approval)

