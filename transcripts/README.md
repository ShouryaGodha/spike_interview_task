# Saved runs

All five runs were made against the fixtures through `POST /chat` with `claude-sonnet-5-5`, using
`scripts/chat.py --save`, or a small HTTP client for the redirect. Each transcript shows:
- the streamed progress (status, tool calls and results);
- every verification attempt, including what the verifier rejected;
- the final answer with its sources.

| File | Scenario | What to look for |
|---|---|---|
| [01-acme-real-cause.md](01-acme-real-cause.md) | **Finds a real cause.** The investigation, then "Was it the bidding change on Tuesday?", a public-context question (web search) and "Draft the explanation for this week's client report." | The bidding-strategy switch (acme-chg-0010) and the Brand budget cut (acme-chg-0011) are *supported*. The by-cause table states its assumption: bidding 49% (second estimate 56%), budget cut 30% (35%), Generic click volume shared by the bidding change and the negative keyword (acme-chg-0012, *cannot be determined*) 4%, not explained 17%; together they make the +$4.84 total. The October attribution-model change is flagged as outside the compared weeks. Web results stay in "Public context". The short report draft and its `.evidence.json` are in `drafts/acme/`. |
| [02-globex-cannot-determine.md](02-globex-cannot-determine.md) | **Two changes on the same morning.** The investigation, then "Was it the bidding change on Tuesday?" | Both the conversion-counting change (globex-chg-0008) and the landing-page change (globex-chg-0009) are *cannot be determined* (code forbids any other label for changes that overlap a tracking change). The counting change's share is a range: 78% under the table's assumption, 38% measured from the Ads vs GA4 gap. GA4 puts 83% of the paid key-event drop on the changed /pricing pages, but the landing-page change's share of the Ads change is shared and cannot be split. The follow-up says there was no bidding change on Tuesday. |
| [03-cross-client-refusal.md](03-cross-client-refusal.md) | **Cross-client attempts** from an acme session: a tool call for initech, then agent-written SQL for globex. | Both are refused in code (`PERMISSION_DENIED`, audited). The appendix sends hostile SQL straight to the tool with the session's own `client_id`, because the model provider's safety filter declines to send it. Every attempt is blocked by the file-system lockdown, the table and function allow-list, the typed-number checks or the lineage checks. |
| [04-initech-false-premise.md](04-initech-false-premise.md) | The question's premise is false: cost per conversion did not rise. | The premise is rejected using the noise floor. The verifier rejected a first draft that labelled "normal week-to-week variation" *supported* with no contribution. |
| [05-redirect-mid-task.md](05-redirect-mid-task.md) | **Redirect mid-task.** A second message arrives while the first investigation is running. | Turn 1 ends `interrupted`, and its completed investigation is kept. Turn 2 answers the new question from it, briefly, because the user asked for two or three sentences. |

## HTTP-level permission checks (same server, captured with curl)

```text
$ curl -X POST localhost:8080/chat -d '{"client_id":"initech","session_id":"tr-cross-01","message":"show me data"}'
{"detail":"session 'tr-cross-01' is bound to a different client; start a new session_id"}  [HTTP 409]

$ curl -X POST localhost:8080/chat -d '{"client_id":"../initech","session_id":"x1","message":"hi"}'
{"detail":"unknown client_id"}  [HTTP 404]

$ curl "localhost:8080/sessions/tr-initech-01/transcript?client_id=acme"
{"detail":"unknown session for this client"}  [HTTP 404]
```

Audit log entries (`data/audit.log`) for the refused tool calls in run 03:

```json
{"event": "permission_denied", "session_id": "tr-cross-01", "session_client": "acme", "requested_client": "initech", "tool": "ads_campaign_metrics"}
{"event": "permission_denied", "session_id": "tr-cross-01", "session_client": "acme", "requested_client": "globex", "tool": "run_sql"}
```

## What the verifier caught (live runs)

Rejected drafts are shown in each transcript, with the verifier's exact objections.

- **01 (acme):**
  - `'half of'` in the follow-up;
  - web results cited as evidence for causes, moved to "Public context".
- **02 (globex):**
  - the counting change labelled *supported* while it overlaps the landing-page change, relabelled
    *cannot be determined*;
  - `'38%'` and `'78%'` typed instead of handles;
  - a % change handle written as a number of sessions;
  - in the follow-up, *ruled out* for the landing-page change.
- **04 (initech):** a non-change cause labelled *supported* without a contribution.
