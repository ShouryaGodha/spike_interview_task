# Write-up: a marketing investigation agent you can check

## Architecture

`POST /chat` (SSE) → FastAPI → **ChatService**: one turn is one agent run, streamed, saved in SQLite and
redirectable (completed tool results are kept). Tools check the session's client in code and query that
client's **locked in-memory DuckDB**; each call writes an **evidence record** (E#) and gives every number a
**fact handle** (F#). A verifier checks the answer before anyone sees it; code renders values, tables, flags
and sources. Pydantic AI (lighter than LangGraph, more structure than a raw SDK loop) supplies typed tools,
the output validator, cancellation and fake models for offline tests.

## Tools and why

| Tool | Why |
|---|---|
| `investigate_metric_change` | The playbook in one call (decompositions, noise floor, change history, before/after vs a control, Ads vs GA4, GA4 pages): few round trips under 10 requests/min |
| `attribute_causes` | Contributions *by cause* plus "not explained", adding up to the total |
| Ads, GA4 and change-history tools; the playbook's steps | Required data (GA4 split paid / non-paid / channel in SQL); other periods or metrics |
| `run_sql` / `search_public_context` | Unanticipated questions in the sandbox / public context kept apart as W# |

## Figures

Tools compute every number (SQL, then `Decimal`, rounded once); the model writes `[[F118]]` and code prints
the value. The verifier is an *allow-list*: digits may appear only in handles, dates, durations, returned
IDs or names from the client's data. It also rejects figures in words; "from X to Y" across metrics, periods
reversed or with a change as a level; a handle with the wrong count, direction or date; unknown handles and
ignored flags. After two retries the user gets only code-rendered evidence. `run_sql` may read only the
client's tables, call approved functions and type only small scaling constants. *Limits:* these are pattern
checks, so a wrong but plausible handle can pass elsewhere (each figure's label is listed under the answer),
and SQL can be bent on purpose (its text is in Sources and the draft's evidence file).

## Causes

- `attribute_causes`: the model names candidate changes; an **assumption stated in the table** maps each to
  the part of its campaign's contribution it acts through (bidding → clicks, CPC, conversion rate; budget →
  clicks; landing page, tracking → conversion rate). Overlaps are *shared*; parts that moved against the
  change are not credited. A tracking change's second estimate is *measured* from the Ads vs GA4 gap (globex:
  78% assumed, 38% measured). acme: bidding 49%, budget 30%, shared 4%, not explained 17%.
- Labels checked in code: one by-cause table per answer; a change overlapping a tracking change can only be
  *cannot be determined*; no *supported* from Ads conversions alone when tracking changed, from a shared
  share, or for seasonality/demand without GA4 evidence. Non-change causes ("Brand lost impression share")
  cite decomposition handles.
- GA4 non-paid is split by channel; organic search is the demand proxy (acme's non-paid drop is an email
  send). Figures from a non-default window carry their period.

## Restrictions and where they are enforced

| Restriction | Where |
|---|---|
| Session bound to one client (409 on reuse); every tool checks `client_id`, refuses and audits | Code |
| Agent SQL: one SELECT over this client's in-memory tables; no files, network, table functions or settings; time, memory, row and size limits | Code (lockdown also tested alone) |
| Change-history emails never loaded; web queries may not contain client identifiers | Code |
| Figures from tools only; flags always printed; web results separate; label rules above | Code |
| Drafts saved for review, never sent; budget, rate, step and tool-call limits | Code |
| Playbook first, reuse context, blame-free client message | Prompt |

*Threat model:* `client_id` is asserted by the caller and there is no login, so the server listens on
127.0.0.1 only; a real deployment needs authenticated users mapped to allowed clients.

## Cost and model choice

Live evals ([evals/results.md](evals/results.md)): five scenarios including a held-out client (renamed IDs,
campaign scheme and money scale), three runs each; checks read the structured answer.

| Model | Checks | Runs fully passed | Cost per set of five |
|---|---|---|---|
| `claude-sonnet-5-5` | 72/72 | 15/15 | $0.45 |
| `claude-haiku-5-5` | 60/72 | 11/15 | $0.03 |

Sonnet is the default: every run passed with the same labels. Haiku is the low-budget fallback; it typed figures more often. Three runs is a
small sample, and the held-out client tests renaming, not a new cause. An investigation costs $0.10–0.20, a
follow-up $0.03–0.06; a cached prompt measured at about a twentieth of its uncached input cost.

## Not without a human, and next steps

Do not let it, unreviewed: send anything to a client, change bids or budgets, close a "cannot be determined"
case, or act on *supported* where money or blame is involved (it means timing and a control line up, not
proof). Next: real connectors behind `DataSource`; day-level before/after splits with intervals; typed
handles (`[[F13:clicks]]`); held-out clients with different causes; process-level sandbox isolation; auth.
