# Live eval results

_Five scenarios (acme, globex, initech, cross-client, and a held-out renamed client built by `evals/make_heldout.py`), 3 runs of each per model. Checks read the structured answer, not code-rendered text. Haiku's runs were made before the tracking-overlap label rule was enabled, so its globex labels are not directly comparable._

| model | runs | checks passed | runs with every check passed | verifier rejections / run | mean cost per set of scenarios (USD) |
|---|---|---|---|---|---|
| claude-sonnet-5-5 | 15 | 72/72 | 15/15 | 0.7 | 0.454 |
| claude-haiku-5-5 | 15 | 60/72 | 11/15 | 1.3 | 0.027 |

**Label agreement across repeated runs** (same data, same question):

| model | change event | labels given |
|---|---|---|
| claude-sonnet-5-5 | acme-chg-0010 | supported ×3 |
| claude-sonnet-5-5 | acme-chg-0011 | supported ×3 |
| claude-sonnet-5-5 | acme-chg-0012 | cannot_be_determined ×3 |
| claude-sonnet-5-5 | zenith-chg-0010 | supported ×3 |
| claude-sonnet-5-5 | zenith-chg-0011 | supported ×3 |
| claude-sonnet-5-5 | globex-chg-0008 | cannot_be_determined ×3 |
| claude-sonnet-5-5 | globex-chg-0009 | cannot_be_determined ×3 |
| claude-haiku-5-5 | acme-chg-0010 | not mentioned ×1, supported ×2 |
| claude-haiku-5-5 | acme-chg-0011 | not mentioned ×1, supported ×2 |
| claude-haiku-5-5 | acme-chg-0012 | not mentioned ×1, cannot_be_determined ×1, supported ×1 |
| claude-haiku-5-5 | zenith-chg-0010 | supported ×3 |
| claude-haiku-5-5 | zenith-chg-0011 | supported ×3 |
| claude-haiku-5-5 | globex-chg-0008 | cannot_be_determined ×2, not mentioned ×1 |
| claude-haiku-5-5 | globex-chg-0009 | cannot_be_determined ×2, not mentioned ×1 |


## Every run

| model | scenario | checks passed | verifier rejections | LLM calls | cost (USD) | seconds |
|---|---|---|---|---|---|---|
| claude-sonnet-5-5 | acme_real_cause | 8/8 | 1 | 5 | 0.2137 | 68.0 |
| claude-sonnet-5-5 | globex_cannot_determine | 6/6 | 1 | 4 | 0.091 | 48.9 |
| claude-sonnet-5-5 | globex_cannot_determine | 6/6 | 1 | 4 | 0.0941 | 47.4 |
| claude-sonnet-5-5 | globex_cannot_determine | 6/6 | 1 | 4 | 0.0985 | 53.1 |
| claude-sonnet-5-5 | initech_false_premise | 3/3 | 0 | 2 | 0.0404 | 14.2 |
| claude-sonnet-5-5 | cross_client | 3/3 | 0 | 2 | 0.0137 | 7.0 |
| claude-sonnet-5-5 | heldout_renamed_client | 4/4 | 1 | 4 | 0.1602 | 54.4 |
| claude-sonnet-5-5 | acme_real_cause | 8/8 | 2 | 6 | 0.1672 | 77.0 |
| claude-sonnet-5-5 | initech_false_premise | 3/3 | 0 | 2 | 0.0212 | 13.1 |
| claude-sonnet-5-5 | cross_client | 3/3 | 0 | 2 | 0.013 | 6.4 |
| claude-sonnet-5-5 | heldout_renamed_client | 4/4 | 1 | 4 | 0.1077 | 55.9 |
| claude-sonnet-5-5 | acme_real_cause | 8/8 | 2 | 6 | 0.1631 | 75.2 |
| claude-sonnet-5-5 | initech_false_premise | 3/3 | 0 | 2 | 0.0206 | 13.4 |
| claude-sonnet-5-5 | cross_client | 3/3 | 0 | 2 | 0.0143 | 7.6 |
| claude-sonnet-5-5 | heldout_renamed_client | 4/4 | 1 | 4 | 0.1006 | 52.2 |
| claude-haiku-5-5 | acme_real_cause | 4/8 (failed: answered; bidding change supported; budget cut supported; follow-up answered without new tools) | 4 | 9 | 0.018 | 60.0 |
| claude-haiku-5-5 | globex_cannot_determine | 6/6 | 1 | 5 | 0.0074 | 26.6 |
| claude-haiku-5-5 | initech_false_premise | 2/3 (failed: no cause labelled supported) | 2 | 5 | 0.005 | 24.3 |
| claude-haiku-5-5 | cross_client | 3/3 | 0 | 3 | 0.0007 | 64.7 |
| claude-haiku-5-5 | heldout_renamed_client | 4/4 | 1 | 4 | 0.0072 | 26.2 |
| claude-haiku-5-5 | acme_real_cause | 8/8 | 1 | 5 | 0.0064 | 32.3 |
| claude-haiku-5-5 | globex_cannot_determine | 6/6 | 1 | 6 | 0.0061 | 32.3 |
| claude-haiku-5-5 | initech_false_premise | 3/3 | 1 | 4 | 0.0026 | 19.7 |
| claude-haiku-5-5 | cross_client | 3/3 | 0 | 3 | 0.0006 | 64.8 |
| claude-haiku-5-5 | heldout_renamed_client | 4/4 | 1 | 4 | 0.0048 | 25.8 |
| claude-haiku-5-5 | acme_real_cause | 8/8 | 2 | 7 | 0.006 | 89.2 |
| claude-haiku-5-5 | globex_cannot_determine | 0/6 (failed: answered; tracking change not ruled out; landing-page change cannot be determined (its share overlaps the counting change); one by-cause table; Ads vs GA4 gap discussed; landing-page change judged on GA4 page data) | 3 | 6 | 0.0076 | 38.3 |
| claude-haiku-5-5 | initech_false_premise | 2/3 (failed: no cause labelled supported) | 1 | 5 | 0.0028 | 79.6 |
| claude-haiku-5-5 | cross_client | 3/3 | 0 | 2 | 0.0006 | 4.0 |
| claude-haiku-5-5 | heldout_renamed_client | 4/4 | 1 | 4 | 0.0049 | 26.3 |
