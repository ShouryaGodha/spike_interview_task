# Transcript — session `tr-initech-01` (client `initech`)

_Created 2026-12-12T23:14:29+00:00_


---

## Turn 1 (completed, model claude-sonnet-5-5, 3 LLM calls, $0.0635)

**Account manager:** Cost per conversion on the Search campaigns rose sharply last week. What happened, and what should we tell the client?

**Agent progress (streamed):**

- _Working on it (model claude-sonnet-5-5; 0 earlier messages in context)._
- _Thinking (model step 1)…_
- tool call `investigate_metric_change` `{"client_id": "initech", "metric": "cost_per_conversion"}`
- _investigate: 1_campaign_metrics_
- _investigate: 2_decompose_by_campaign_
- _investigate: 3_decompose_by_device_
- _investigate: 4_decompose_by_keyword_
- _investigate: 5_weekly_trend_
- _investigate: 6_change_history_
- _investigate: 8_ads_vs_ga4_
- _investigate: 9_ga4_paid_landing_pages_
  - result: evidence E1, E2, E3, E4, E5, E6, E7, E8; 1 flag(s)
- _Thinking (model step 2)…_
- verification attempt 1: **REJECTED** (28 figures, 8 citations)
  - caught: causes[2] ('Normal week-to-week variation') is supported: give its contribution with handles from the decomposition (e.g. a campaign's click-volume effect) or from attribute_causes.
- _Thinking (model step 3)…_
- verification attempt 2: **passed** (28 figures, 8 citations)

**Agent answer:**

## The premise doesn't hold. Search cost per conversion did not rise last week. It was flat to slightly lower, from **$17.69** to **$17.48** (**-1.2%**), which is within normal week-to-week variation [E1][E5].

_Client: Initech Supplies (initech) · Google Ads 555-010-2030 · GA4 properties/630003 · currency USD_

Comparing 2026-11-30 to 2026-12-06 with 2026-11-23 to 2026-11-29: spend was essentially unchanged, from **$502.26** to **$503.63**. Conversions edged up from **28.39** to **28.82**. Clicks were about the same, from **704** to **696** [E1].

Weekly cost per conversion over the previous seven weeks ran from **$17.01** to **$18.18**, with a mean of **$17.57**. The latest week is **-0.5%** versus that mean. The largest earlier week-over-week move was **5.2%**, bigger than last week's change. The flag says the change may be normal variation [E5]. _(E5: complete weeks 2026-10-12 to 2026-12-06)_

There is only one Search campaign, so the campaign split accounts for all of the small decline (**-$0.22**) [E2]. By device, desktop improved by **-$0.41** and mobile worsened by **+$0.19**. Mobile CPC rose, with a CPC effect of **+$0.32** [E3]. Those are small offsetting arithmetic movements. They are not evidence of a problem.

By keyword, 'red swingline stapler' (phrase) added **+$0.29** to cost per conversion, while 'initech staplers' (exact) reduced it by **-$0.41** [E4]. These are drivers, not causes, and the amounts are small.

The change history has no events from 2026-11-16 to 2026-12-06. No bid, budget, keyword, ad, landing-page or tracking edits could explain a shift [E6].

GA4 google / cpc key events were flat, from **25.54** to **25.60**. Paid landing-page conversion rate was also steady, from **3.9%** to **4.0%** [E7][E8]. Search conversion rate was **4.0%** in the earlier week and **4.1%** last week [E1].

### Suspected causes

| Suspected cause | Label | Contribution | Evidence |
|---|---|---|---|
| Bid, budget, keyword, ad, landing-page or tracking change | **Ruled out** | — | E6, E1 |
| Mobile CPC increase / 'red swingline stapler' phrase keyword | **Cannot be determined** | Mobile contributed **+$0.19** and the phrase keyword **+$0.29** to the change between 2026-11-23..2026-11-29 and 2026-11-30..2026-12-06. Desktop (**-$0.41**) and the exact keyword (**-$0.41**) offset them. | E3, E4, E5 |

- **Ruled out — Bid, budget, keyword, ad, landing-page or tracking change:** The change history is empty for 2026-11-16 to 2026-12-06, so no change event exists that could have moved cost per conversion. The metric did not rise anyway [E6][E1].
- **Cannot be determined — Mobile CPC increase / 'red swingline stapler' phrase keyword:** No change event or other evidence explains these movements, and they are small relative to the normal weekly range [E3][E4][E5].

### How the change breaks down

**Contribution to the change in cost_per_conversion by campaign**

| segment | cost A | cost B | conversions A | conversions B | contribution | share of change |
|---|---|---|---|---|---|---|
| Search - INITECH-CANARY-7f3a9c | $502.26 | $503.63 | 28.39 | 28.82 | -$0.22 | 100.0% |
| Rounding remainder (display only) |  |  |  |  | $0.00 |  |
| TOTAL CHANGE |  |  |  |  | -$0.22 | 100.0% |

**Factor split of each segment's contribution to cost_per_conversion**

| segment | click volume effect | CPC effect | conversion-rate effect | total |
|---|---|---|---|---|
| Search - INITECH-CANARY-7f3a9c | $0.00 | +$0.25 | -$0.47 | -$0.22 |

_[E2] cost_per_conversion = sum(cost) / sum(conversions). Contribution of segment s = dcost_s x (1/conversions_A + 1/conversions_B)/2 - dconversions_s x (cost_A + cost_B) / (2 x conversions_A x conversions_B), times 1. This is an exact identity: contributions sum to the total change; only display rounding remains. Factor split per segment (midpoint weights, also exact): cost = clicks x CPC and conversions = clicks x conversion rate, giving click-volume, CPC and conversion-rate effects._

**Contribution to the change in cost_per_conversion by device**

| segment | cost A | cost B | conversions A | conversions B | contribution | share of change |
|---|---|---|---|---|---|---|
| DESKTOP | $276.47 | $272.58 | 16.68 | 17.12 | -$0.41 | 187.8% |
| MOBILE | $225.79 | $231.05 | 11.71 | 11.70 | +$0.19 | -87.8% |
| Rounding remainder (display only) |  |  |  |  | $0.00 |  |
| TOTAL CHANGE |  |  |  |  | -$0.22 | 100.0% |

**Factor split of each segment's contribution to cost_per_conversion**

| segment | click volume effect | CPC effect | conversion-rate effect | total |
|---|---|---|---|---|
| DESKTOP | $0.00 | -$0.08 | -$0.33 | -$0.41 |
| MOBILE | -$0.01 | +$0.32 | -$0.12 | +$0.19 |

_[E3] cost_per_conversion = sum(cost) / sum(conversions). Contribution of segment s = dcost_s x (1/conversions_A + 1/conversions_B)/2 - dconversions_s x (cost_A + cost_B) / (2 x conversions_A x conversions_B), times 1. This is an exact identity: contributions sum to the total change; only display rounding remains. Factor split per segment (midpoint weights, also exact): cost = clicks x CPC and conversions = clicks x conversion rate, giving click-volume, CPC and conversion-rate effects._

**Contribution to the change in cost_per_conversion by keyword**

| segment | cost A | cost B | conversions A | conversions B | contribution | share of change |
|---|---|---|---|---|---|---|
| Search - INITECH-CANARY-7f3a9c / initech staplers / EXACT | $259.36 | $259.68 | 17.29 | 17.98 | -$0.41 | 190.8% |
| Search - INITECH-CANARY-7f3a9c / red swingline stapler / PHRASE | $164.48 | $165.37 | 7.49 | 7.07 | +$0.29 | -133.7% |
| Search - INITECH-CANARY-7f3a9c / tps report covers / BROAD | $78.42 | $78.58 | 3.61 | 3.77 | -$0.09 | 42.9% |
| Rounding remainder (display only) |  |  |  |  | -$0.01 |  |
| TOTAL CHANGE |  |  |  |  | -$0.22 | 100.0% |

**Factor split of each segment's contribution to cost_per_conversion**

| segment | click volume effect | CPC effect | conversion-rate effect | total |
|---|---|---|---|---|
| Search - INITECH-CANARY-7f3a9c / initech staplers / EXACT | $0.00 | +$0.04 | -$0.45 | -$0.41 |
| Search - INITECH-CANARY-7f3a9c / red swingline stapler / PHRASE | -$0.03 | +$0.18 | +$0.14 | +$0.29 |
| Search - INITECH-CANARY-7f3a9c / tps report covers / BROAD | -$0.01 | +$0.05 | -$0.13 | -$0.09 |

_[E4] cost_per_conversion = sum(cost) / sum(conversions). Contribution of segment s = dcost_s x (1/conversions_A + 1/conversions_B)/2 - dconversions_s x (cost_A + cost_B) / (2 x conversions_A x conversions_B), times 1. This is an exact identity: contributions sum to the total change; only display rounding remains. Factor split per segment (midpoint weights, also exact): cost = clicks x CPC and conversions = clicks x conversion rate, giving click-volume, CPC and conversion-rate effects._

### Gaps, assumptions and data-quality flags

- Mandatory flag WITHIN_NORMAL_RANGE: the latest week is within the range of the previous seven weeks [E5].
- Ads and GA4 differ in level. Ads counted more conversions than GA4 google / cpc, with a gap of **+1.3 pp**. The gap is stable and neither source shows a rise, so it doesn't change the conclusion. GA4 has no campaign dimension, so it is compared with all Google Ads campaigns [E7].
- Non-paid GA4 key events rose, driven mainly by organic search (**+12.3%**). That is a demand signal, separate from paid performance, and is not a cause of any Search cost per conversion change [E7].
- If the account manager was looking at a different period, device or campaign type, the result could differ. This analysis covers the Search campaign type only, for the default weeks.
- `WITHIN_NORMAL_RANGE` (high, raised by code in [E5]): The latest week's cost_per_conversion is within the range of the previous 7 weeks; the change may be normal variation.
- `NON_PAID_MIX` (info, raised by code in [E7]): The change in non-paid GA4 key events is driven mainly by organic_search (80.0% of the non-paid change). Organic search, the best proxy for underlying demand, changed +12.3%. Do not read the non-paid total as a demand signal; name the channel.
- `GA4_NO_CAMPAIGN_DIMENSION` (info, raised by code in [E7]): GA4 data has no campaign dimension: SEARCH campaigns cannot be isolated in GA4, so GA4 google / cpc is compared with all Google Ads campaigns.

### What to tell the client

> Search cost per conversion was steady last week, going from **$17.69** to **$17.48** (**-1.2%**). Spend, clicks and conversions were all close to the previous week, and the figure sits within its usual range over the past two months. We made no changes to the account in this period. We'll keep an eye on mobile CPC and the 'red swingline stapler' keyword, which moved slightly the wrong way, but nothing needs fixing. If you saw a higher figure somewhere, tell us which report or date range it came from and we'll reconcile it.

_Comparison periods: current period B = 2026-11-30 to 2026-12-06, compared with A = 2026-11-23 to 2026-11-29._

### Sources

- **[E1]** `ads_campaign_metrics` (data) · params `{"client_id": "initech", "group_by": "campaign", "campaign_type": "SEARCH", "via": "investigate_metric_change"}`
  - Filters: ads_campaign_daily; A = 2026-11-23 to 2026-11-29, B = 2026-11-30 to 2026-12-06; campaign_type = SEARCH
  - Source ads_campaign_daily.row_id: initech-adscamp-000085..000112 — 28 IDs
  - Calculation: Sums per group and period in SQL; ratios computed in Python Decimal from the sums (cost/conversions, cost/clicks, conversions/clicks, clicks/impressions); impression share = impressions / eligible impressions.
  <details><summary>Query</summary>

```sql
SELECT "campaign_name", sum(impressions) AS impressions, sum(clicks) AS clicks, sum(cost) AS cost, sum(conversions) AS conversions, sum(conversions_value) AS conversions_value, count(*) AS n_rows, count(DISTINCT date) AS n_days, list(row_id ORDER BY row_id) AS row_ids , sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share END) AS eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_budget_lost_impression_share END) AS budget_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_rank_lost_impression_share END) AS rank_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions END) AS share_impressions FROM ads_campaign_daily WHERE date BETWEEN '2026-11-23' AND '2026-11-29' AND upper(campaign_type) = upper('SEARCH') GROUP BY "campaign_name" ORDER BY "campaign_name"
-- +1 more query of the same form (other period / group); all SQL: GET /sessions/tr-initech-01/evidence/E1?client_id=<client>
```
</details>
- **[E5]** `weekly_trend` (data) · params `{"client_id": "initech", "metric": "cost_per_conversion", "campaign_type": "SEARCH", "via": "investigate_metric_change"}`
  - Filters: ads_campaign_daily; complete Mon-Sun weeks 2026-10-12 to 2026-12-06; campaign_type = SEARCH
  - Source ads_campaign_daily.row_id: initech-adscamp-000001..000112 — 112 IDs
  - Calculation: cost_per_conversion per complete week from weekly sums; week-over-week % changes; range of the weeks before the latest week.
  <details><summary>Query</summary>

```sql
SELECT sum(impressions) AS impressions, sum(clicks) AS clicks, sum(cost) AS cost, sum(conversions) AS conversions, sum(conversions_value) AS conversions_value, count(*) AS n_rows, count(DISTINCT date) AS n_days, list(row_id ORDER BY row_id) AS row_ids , sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share END) AS eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_budget_lost_impression_share END) AS budget_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_rank_lost_impression_share END) AS rank_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions END) AS share_impressions FROM ads_campaign_daily WHERE date BETWEEN '2026-10-12' AND '2026-10-18' AND upper(campaign_type) = upper('SEARCH')
-- +1 more query of the same form (other period / group); all SQL: GET /sessions/tr-initech-01/evidence/E5?client_id=<client>
```
</details>
- **[E2]** `decompose_metric_change` (data) · params `{"client_id": "initech", "metric": "cost_per_conversion", "campaign_type": "SEARCH", "via": "investigate_metric_change", "segment_by": "campaign"}`
  - Filters: ads_campaign_daily; A = 2026-11-23 to 2026-11-29, B = 2026-11-30 to 2026-12-06; segment_by = campaign; campaign_type = SEARCH
  - Source ads_campaign_daily.row_id: initech-adscamp-000085..000112 — 28 IDs
  - Calculation: cost_per_conversion = sum(cost) / sum(conversions). Contribution of segment s = dcost_s x (1/conversions_A + 1/conversions_B)/2 - dconversions_s x (cost_A + cost_B) / (2 x conversions_A x conversions_B), times 1. This is an exact identity: contributions sum to the total change; only display rounding remains. Factor split per segment (midpoint weights, also exact): cost = clicks x CPC and conversions = clicks x conversion rate, giving click-volume, CPC and conversion-rate effects.
  <details><summary>Query</summary>

```sql
SELECT "campaign_name", sum(impressions) AS impressions, sum(clicks) AS clicks, sum(cost) AS cost, sum(conversions) AS conversions, sum(conversions_value) AS conversions_value, count(*) AS n_rows, count(DISTINCT date) AS n_days, list(row_id ORDER BY row_id) AS row_ids , sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share END) AS eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_budget_lost_impression_share END) AS budget_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_rank_lost_impression_share END) AS rank_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions END) AS share_impressions FROM ads_campaign_daily WHERE date BETWEEN '2026-11-23' AND '2026-11-29' AND upper(campaign_type) = upper('SEARCH') GROUP BY "campaign_name" ORDER BY "campaign_name"
-- +1 more query of the same form (other period / group); all SQL: GET /sessions/tr-initech-01/evidence/E2?client_id=<client>
```
</details>
- **[E3]** `decompose_metric_change` (data) · params `{"client_id": "initech", "metric": "cost_per_conversion", "campaign_type": "SEARCH", "via": "investigate_metric_change", "segment_by": "device"}`
  - Filters: ads_campaign_daily; A = 2026-11-23 to 2026-11-29, B = 2026-11-30 to 2026-12-06; segment_by = device; campaign_type = SEARCH
  - Source ads_campaign_daily.row_id: initech-adscamp-000085..000112 — 28 IDs
  - Calculation: cost_per_conversion = sum(cost) / sum(conversions). Contribution of segment s = dcost_s x (1/conversions_A + 1/conversions_B)/2 - dconversions_s x (cost_A + cost_B) / (2 x conversions_A x conversions_B), times 1. This is an exact identity: contributions sum to the total change; only display rounding remains. Factor split per segment (midpoint weights, also exact): cost = clicks x CPC and conversions = clicks x conversion rate, giving click-volume, CPC and conversion-rate effects.
  <details><summary>Query</summary>

```sql
SELECT "device", sum(impressions) AS impressions, sum(clicks) AS clicks, sum(cost) AS cost, sum(conversions) AS conversions, sum(conversions_value) AS conversions_value, count(*) AS n_rows, count(DISTINCT date) AS n_days, list(row_id ORDER BY row_id) AS row_ids , sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share END) AS eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_budget_lost_impression_share END) AS budget_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_rank_lost_impression_share END) AS rank_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions END) AS share_impressions FROM ads_campaign_daily WHERE date BETWEEN '2026-11-23' AND '2026-11-29' AND upper(campaign_type) = upper('SEARCH') GROUP BY "device" ORDER BY "device"
-- +1 more query of the same form (other period / group); all SQL: GET /sessions/tr-initech-01/evidence/E3?client_id=<client>
```
</details>
- **[E4]** `decompose_metric_change` (data) · params `{"client_id": "initech", "metric": "cost_per_conversion", "campaign_type": "SEARCH", "via": "investigate_metric_change", "segment_by": "keyword"}`
  - Filters: ads_keyword_daily; A = 2026-11-23 to 2026-11-29, B = 2026-11-30 to 2026-12-06; segment_by = keyword; keyword table (Search campaigns only)
  - Source ads_keyword_daily.row_id: initech-adskw-000253..000336 — 84 IDs
  - Calculation: cost_per_conversion = sum(cost) / sum(conversions). Contribution of segment s = dcost_s x (1/conversions_A + 1/conversions_B)/2 - dconversions_s x (cost_A + cost_B) / (2 x conversions_A x conversions_B), times 1. This is an exact identity: contributions sum to the total change; only display rounding remains. Factor split per segment (midpoint weights, also exact): cost = clicks x CPC and conversions = clicks x conversion rate, giving click-volume, CPC and conversion-rate effects.
  <details><summary>Query</summary>

```sql
SELECT "campaign_name", "keyword", "match_type", sum(impressions) AS impressions, sum(clicks) AS clicks, sum(cost) AS cost, sum(conversions) AS conversions, sum(conversions_value) AS conversions_value, count(*) AS n_rows, count(DISTINCT date) AS n_days, list(row_id ORDER BY row_id) AS row_ids FROM ads_keyword_daily WHERE date BETWEEN '2026-11-23' AND '2026-11-29' GROUP BY "campaign_name", "keyword", "match_type" ORDER BY "campaign_name", "keyword", "match_type"
-- +1 more query of the same form (other period / group); all SQL: GET /sessions/tr-initech-01/evidence/E4?client_id=<client>
```
</details>
- **[E7]** `ads_ga4_crosscheck` (data) · params `{"client_id": "initech", "via": "investigate_metric_change"}`
  - Filters: A = 2026-11-23 to 2026-11-29, B = 2026-11-30 to 2026-12-06; Google Ads conversions (all campaigns and SEARCH only) vs GA4 key events split by traffic class and non-paid channel (google_ads_paid = source 'google' with medium cpc/ppc/paid; other_paid = other paid mediums (e.g. bing/cpc, paid_social, display); non_paid = organic, (direct)/none, referral, email, social; anything else = unclassified; non_paid is split into channels organic_search (medium organic), direct, email, referral and other_non_paid). GA4 has no campaign dimension, so GA4 google / cpc is compared with ALL Google Ads campaigns.
  - Source ads_campaign_daily.row_id: initech-adscamp-000085..000112 — 28 IDs
  - Source ga4_source_medium.row_id: initech-ga4sm-000127..000168 — 42 IDs
  - Calculation: Period sums; % change A→B; gap = Ads % change minus GA4 google_ads_paid % change; daily ratio of Ads conversions to GA4 google_ads_paid key events.
  <details><summary>Query</summary>

```sql
SELECT sum(impressions) AS impressions, sum(clicks) AS clicks, sum(cost) AS cost, sum(conversions) AS conversions, sum(conversions_value) AS conversions_value, count(*) AS n_rows, count(DISTINCT date) AS n_days, list(row_id ORDER BY row_id) AS row_ids , sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share END) AS eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_budget_lost_impression_share END) AS budget_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions / search_impression_share * search_rank_lost_impression_share END) AS rank_lost_eligible, sum(CASE WHEN search_impression_share > 0 THEN impressions END) AS share_impressions FROM ads_campaign_daily WHERE date BETWEEN '2026-11-23' AND '2026-11-29'
-- +21 more queries of the same form (other period / group); all SQL: GET /sessions/tr-initech-01/evidence/E7?client_id=<client>
```
</details>
- **[E8]** `ga4_landing_page_metrics` (data) · params `{"client_id": "initech", "traffic_classes": ["google_ads_paid"], "via": "investigate_metric_change"}`
  - Filters: ga4_landing_page; A = 2026-11-23 to 2026-11-29, B = 2026-11-30 to 2026-12-06; traffic_class in [google_ads_paid]; traffic classes: google_ads_paid = source 'google' with medium cpc/ppc/paid; other_paid = other paid mediums (e.g. bing/cpc, paid_social, display); non_paid = organic, (direct)/none, referral, email, social; anything else = unclassified; non_paid is split into channels organic_search (medium organic), direct, email, referral and other_non_paid
  - Source ga4_landing_page.row_id: initech-ga4lp-000253..000254, initech-ga4lp-000259..000260, initech-ga4lp-000265..000266, initech-ga4lp-000271..000272, initech-ga4lp-000277..000278, initech-ga4lp-000283..000284 (+8 more ranges) — 28 IDs
  - Calculation: Sums per group in SQL; conversion_rate = key_event_conversions / sessions; revenue_per_session = purchase_revenue / sessions (Python Decimal).
  <details><summary>Query</summary>

```sql
SELECT "landing_page", sum(sessions) AS sessions, sum(total_users) AS total_users, sum(engaged_sessions) AS engaged_sessions, sum(key_event_conversions) AS key_event_conversions, sum(purchase_revenue) AS purchase_revenue, count(*) AS n_rows, count(DISTINCT date) AS n_days, list(row_id ORDER BY row_id) AS row_ids FROM (SELECT *, session_source || ' / ' || session_medium AS source_medium, CASE WHEN lower(session_source) = 'google' AND lower(session_medium) IN ('cpc','ppc','paid','paidsearch','paid_search') THEN 'google_ads_paid' WHEN lower(session_medium) IN ('cpc', 'ppc', 'paid', 'paidsearch', 'paid_search', 'paid_social', 'paidsocial', 'display', 'cpm', 'cpv', 'cpa', 'banner', 'retargeting') THEN 'other_paid' WHEN lower(session_medium) IN ('organic', 'none', '(none)', 'referral', 'email', 'social', 'organic_social', 'sms', 'push', 'newsletter') THEN 'non_paid' ELSE 'unclassified' END AS traffic_class, CASE WHEN (CASE WHEN lower(session_source) = 'google' AND lower(session_medium) IN ('cpc','ppc','paid','paidsearch','paid_search') THEN 'google_ads_paid' WHEN lower(session_medium) IN ('cpc', 'ppc', 'paid', 'paidsearch', 'paid_search', 'paid_social', 'paidsocial', 'display', 'cpm', 'cpv', 'cpa', 'banner', 'retargeting') THEN 'other_paid' WHEN lower(session_medium) IN ('organic', 'none', '(none)', 'referral', 'email', 'social', 'organic_social', 'sms', 'push', 'newsletter') THEN 'non_paid' ELSE 'unclassified' END) <> 'non_paid' THEN (CASE WHEN lower(session_source) = 'google' AND lower(session_medium) IN ('cpc','ppc','paid','paidsearch','paid_search') THEN 'google_ads_paid' WHEN lower(session_medium) IN ('cpc', 'ppc', 'paid', 'paidsearch', 'paid_search', 'paid_social', 'paidsocial', 'display', 'cpm', 'cpv', 'cpa', 'banner', 'retargeting') THEN 'other_paid' WHEN lower(session_medium) IN ('organic', 'none', '(none)', 'referral', 'email', 'social', 'organic_social', 'sms', 'push', 'newsletter') THEN 'non_paid' ELSE 'unclassified' END) WHEN lower(session_medium) = 'organic' THEN 'organic_search' WHEN lower(session_medium) IN ('none', '(none)') OR lower(session_source) = '(direct)' THEN 'direct' WHEN lower(session_medium) IN ('email', 'newsletter') THEN 'email' WHEN lower(session_medium) = 'referral' THEN 'referral' ELSE 'other_non_paid' END AS channel FROM ga4_landing_page) t WHERE date BETWEEN '2026-11-23' AND '2026-11-29' AND traffic_class IN ('google_ads_paid') GROUP BY "landing_page" ORDER BY "landing_page"
-- +1 more query of the same form (other period / group); all SQL: GET /sessions/tr-initech-01/evidence/E8?client_id=<client>
```
</details>
- **[E6]** `ads_change_history` (data) · params `{"client_id": "initech", "via": "investigate_metric_change"}`
  - Filters: ads_change_history; local dates 2026-11-16 to 2026-12-06 (America/New_York): the two periods plus one week before
  - Source ads_change_history.change_event_id: none
  - Calculation: Category, campaign mapping, local time and weekday derived in Python; user emails withheld.
  <details><summary>Query</summary>

```sql
SELECT * FROM ads_change_history ORDER BY timestamp_utc, change_event_id
```
</details>

**Figures used** (each computed by the tool named in its evidence record)

| Figure | Value | What it is | Evidence |
|---|---|---|---|
| F9 | $17.69 | TOTAL (filtered) · cost_per_conversion · A | E1 |
| F10 | $17.48 | TOTAL (filtered) · cost_per_conversion · B | E1 |
| F12 | -1.2% | TOTAL (filtered) · cost_per_conversion · % change | E1 |
| F1 | $502.26 | TOTAL (filtered) · cost · A | E1 |
| F2 | $503.63 | TOTAL (filtered) · cost · B | E1 |
| F5 | 28.39 | TOTAL (filtered) · conversions · A | E1 |
| F6 | 28.82 | TOTAL (filtered) · conversions · B | E1 |
| F13 | 704 | TOTAL (filtered) · clicks · A | E1 |
| F14 | 696 | TOTAL (filtered) · clicks · B | E1 |
| F152 | $17.01 | cost_per_conversion · lowest week before latest | E5 |
| F153 | $18.18 | cost_per_conversion · highest week before latest | E5 |
| F154 | $17.57 | cost_per_conversion · mean of weeks before latest | E5 |
| F155 | -0.5% | cost_per_conversion · latest week vs mean of earlier weeks (% change) | E5 |
| F156 | 5.2% | cost_per_conversion · largest absolute WoW % change before latest week | E5 |
| F63 | -$0.22 | Search - INITECH-CANARY-7f3a9c · contribution to cost_per_conversion change | E2 |
| F79 | -$0.41 | DESKTOP · contribution to cost_per_conversion change | E3 |
| F85 | +$0.19 | MOBILE · contribution to cost_per_conversion change | E3 |
| F98 | +$0.32 | MOBILE · CPC effect on cost_per_conversion | E3 |
| F111 | +$0.29 | Search - INITECH-CANARY-7f3a9c / red swingline stapler / PHRASE · contribution to cost_per_conversion change | E4 |
| F105 | -$0.41 | Search - INITECH-CANARY-7f3a9c / initech staplers / EXACT · contribution to cost_per_conversion change | E4 |
| F165 | 25.54 | GA4 · google_ads_paid (google / cpc) · key_event_conversions · A | E7 |
| F166 | 25.60 | GA4 · google_ads_paid (google / cpc) · key_event_conversions · B | E7 |
| F238 | 3.9% | TOTAL (filtered) · conversion_rate · A | E8 |
| F239 | 4.0% | TOTAL (filtered) · conversion_rate · B | E8 |
| F21 | 4.0% | TOTAL (filtered) · conversion_rate · A | E1 |
| F22 | 4.1% | TOTAL (filtered) · conversion_rate · B | E1 |
| F185 | +1.3 pp | Ads conversions % change minus GA4 google_ads_paid key events % change | E7 |
| F180 | +12.3% | GA4 · non_paid · organic_search · key_event_conversions · % change | E7 |


_Verification: 28 figures and 8 citations checked against tool output; every figure above was printed from a tool result. The verifier rejected 1 earlier draft(s): causes[2] ('Normal week-to-week variation') is supported: give its contribution with handles from the decomposition (e.g. a campaign's click-volume effect) or from attribute_causes._

