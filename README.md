# Marketing investigation agent (Google Ads + GA4)

A chat agent that answers "why did this metric change, and what do we tell the client?" from Google Ads and
GA4 data, with every figure traceable to the rows, filters and query that produced it.

- **Figures come only from code.** Tools compute every number in SQL + Python `Decimal`. The model refers to
  figures by handle (`[[F12]]`) and the server prints the value, so every printed figure is a tool's output.
- **Verified before you see it.** A deterministic, allow-list verifier: digits may appear only in handles,
  dates, IDs and names from the client's data. It also rejects figures in words, a change handle used as a
  period value, uncited causes and unacknowledged data-quality flags, and sends the problems back to the
  model. (It cannot judge whether a correct handle is described correctly; the label of every figure used
  is listed under the answer for review.)
- **Honest causes.** An exact decomposition adds up to the total change, and `attribute_causes` turns it
  into contributions *by cause* (fixed rules per kind of change, shared parts shown as shared) plus an
  explicit "not explained" row that sum to the total, with a second method alongside. Each cause is labelled
  *supported*, *ruled out* or *cannot be determined*; code enforces the label rules that can be checked.
- **Paid vs organic, by channel.** GA4 traffic is classified in code, and non-paid traffic is split into
  organic search, direct, email and referral. Organic search is the demand proxy.
- **Client isolation in code.** Every tool checks the session's client. Agent-written SQL runs in a
  locked DuckDB sandbox that holds only that client's rows, may read only its tables and call approved
  functions. The server listens on 127.0.0.1: there is no login, so `client_id` is trusted as given.

## Deliverables

| | |
|---|---|
| Write-up (architecture, tools, figure controls, restrictions, next steps) | [WRITEUP.md](WRITEUP.md) |
| Narrated screen recording (3:03): investigation, follow-up, cross-client refusal, redirect | [demo/demo.mp4](demo/demo.mp4) |
| Saved transcripts: real cause, cannot determine, cross-client, false premise, redirect | [transcripts/](transcripts/README.md) |
| Example client report draft: short summary, causes, client message, source list (needs reviewer approval) | [drafts/acme/](drafts/acme/) |
| Live model comparison | [evals/results.md](evals/results.md) |

## Run it (about 5 minutes)

Requirements: Python 3.11–3.13 and [uv](https://docs.astral.sh/uv/) (or pip; see below).

```bash
uv sync                          # install pinned dependencies
cp .env.example .env             # then set LLM_API_KEY=... in .env
make run                         # = uv run uvicorn app.main:app --host 127.0.0.1 --port 8080
```

Then open <http://localhost:8080> for the chat UI (ChatGPT-style: client picker and recent chats in the sidebar, live
agent activity on each reply, sources folded away, light and dark themes), or call the API directly:

```bash
curl -N -X POST http://localhost:8080/chat -H 'Content-Type: application/json' \
  -d '{"client_id": "acme", "session_id": "s-123", "message": "What happened to cost per conversion last week?"}'
```

The CLI streams progress and can save a transcript:

```bash
uv run python scripts/chat.py --client acme --session s-123 "Cost per conversion on the Search campaigns rose sharply last week. What happened?"
uv run python scripts/chat.py --client acme --session s-123 --save transcripts/my-run.md "Was it the bidding change on Tuesday?"
```

Without uv: `python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt`, then
`uvicorn app.main:app --port 8080`.

### Use a different data directory

Set `FIXTURES_DIR` (default `./fixtures`). The layout is `<FIXTURES_DIR>/<client_id>/{meta.json,
ads_campaign_daily.json, ads_keyword_daily.json, ads_change_history.json, ga4_source_medium.json,
ga4_landing_page.json}`. Client IDs are whatever directories exist; nothing is hard-coded.

```bash
FIXTURES_DIR=/path/to/your/data make run
```

"Last week" is the most recent complete Monday–Sunday week on or before `meta.data_end`; the comparison
is the week before. Any other dates can be asked for in the chat.

## Configuration (environment variables or `.env`)

| Variable | Default | Purpose |
|---|---|---|
| `LLM_BASE_URL` | `https://litellm.internal.getspike.co` | LiteLLM proxy (OpenAI-compatible) |
| `LLM_API_KEY` | — | proxy key (never committed) |
| `LLM_MODEL` | `claude-sonnet-5-5` | investigation model |
| `LLM_MODEL_FAST` | `claude-haiku-5-5` | used when the remaining budget drops below `BUDGET_FAST_BELOW_USD` |
| `LLM_THINKING` | `low` | reasoning effort (`minimal`/`low`/`medium`/`high`/`off`) |
| `LLM_RPM` | `8` | client-side rate limit (proxy allows 10/min) |
| `BUDGET_TOTAL_USD` / `BUDGET_RESERVE_USD` | `20` / `1` | the server stops calling the LLM when the reserve is reached |
| `BUDGET_SESSION_USD` | `1.5` | per-session spend cap |
| `FIXTURES_DIR` | `./fixtures` | data directory |
| `WEB_SEARCH_ENABLED` | `true` | public web search tool (DuckDuckGo via `ddgs`) |
| `DB_PATH` | `./data/app.db` | SQLite session store |

## API

| Endpoint | Description |
|---|---|
| `POST /chat` | `{"client_id", "session_id", "message"}` → `text/event-stream`. Event types: `user`, `status`, `tool_call`, `tool_result`, `verification`, `answer_delta`, `final`, `interrupted`, `error`. A session is bound to its first `client_id` (another client → 409; unknown client → 404). Sending a message while a turn is running redirects it: the running turn ends with `interrupted`, keeping completed tool results. Progress events stream live; the answer itself is sent (as `answer_delta` chunks, then `final`) only after it has passed verification, so unverified text is never shown. |
| `GET /` | Chat UI |
| `GET /clients` | Clients in `FIXTURES_DIR` (for the UI) |
| `GET /health` | Model in use and remaining budget |
| `GET /sessions/{id}?client_id=…` | Turns, status, cost |
| `GET /sessions/{id}/transcript?client_id=…` | Markdown transcript (progress, verification, answers) |
| `GET /sessions/{id}/evidence/{E#}?client_id=…` | Full evidence record: all SQL, every source row ID, facts |

## Tests

```bash
make test        # offline: 324 tests, no LLM calls (models are scripted)
make lint        # ruff
make evals       # live scenario checks against the real model, incl. a held-out renamed client (costs money; capped)
uv run python scripts/isolation_check.py   # hostile agent SQL sent straight to run_sql; offline
```

The offline suite covers:

- **Permissions:** every tool refuses other clients, including spoofed IDs such as `INITECH` or `../initech`, and refusals are audited.
- **Sandbox:** 24 escape attempts are blocked (file readers, ATTACH, COPY, INSTALL, SET, PRAGMA, writes, multiple statements), each tested again with the SQL allow-list switched off so the DuckDB lockdown alone holds; plus table functions (`unnest`, `range`, `query`, `duckdb_settings`), numbers typed into result columns, invented row IDs, Python-variable scans and runaway queries.
- **Canary sweep:** no other client's data appears in any output.
- **Figures:** tool figures equal an independent recomputation from the raw JSON, and decomposition tables add up.
- **Verifier:** it catches typed figures (the "what it caught" case), figures in words, year-shaped numbers, web and SQL strings used as figures, a change handle in "from X to Y", unknown handles, web evidence used as client evidence, and the label rules. Known bypass attempts and wording that must stay allowed are regression tests.
- **Causes:** contributions by cause plus the remainder equal the total exactly; the same evidence always gives the same split; overlapping changes are shown as shared; the GA4 landing-page check.
- **Chat flows:** streaming, follow-up reuse with no new tool calls, durability across a restart, redirecting a turn mid-task, report drafts, and a different data directory with different client IDs.
- **LLM client:** 429 back-off, the shared rate limiter and the budget guards.

## Layout

```
app/
  main.py          FastAPI app (SSE /chat, UI, sessions, transcripts)
  runner.py        turn execution, streaming events, redirect/cancel, drafts, transcripts
  agent.py         Pydantic AI agent: tool registration + verification (output validator)
  prompts.py       instructions
  answer.py        structured answer schema (figures as [[F#]] handles)
  verify.py        deterministic verifier
  render.py        Markdown rendering from the evidence ledger (tables, flags, sources)
  evidence.py      evidence records (E#/W#) and fact handles (F#)
  guard.py         client permission check + audit log
  llm.py           LiteLLM client: rate limiter, retries, cost tracking, budgets, prompt caching
  sessions.py      SQLite store: sessions, history, evidence, turns, events, usage
  data/source.py   the only code that reads data files (swap for real APIs here)
  data/sandbox.py  per-client locked DuckDB database
  tools/           ads, ga4, analysis (decomposition, attribution, trend, impact, cross-check, playbook), sql, web
scripts/chat.py    CLI client
scripts/isolation_check.py  hostile agent SQL against the sandbox (offline)
evals/             live eval harness + results
transcripts/       saved runs
drafts/            client report drafts written by the agent (need reviewer approval)
```

## Demo

`demo/demo.mp4` is a narrated recording of the web UI (Playwright drives the UI; voice by
[Underdog Woof](https://huggingface.co/LoyalAI/Underdog-Woof), non-commercial licence).
