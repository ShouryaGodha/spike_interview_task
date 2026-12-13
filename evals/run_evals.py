"""Live scenario checks against the real LLM (costs money; capped).

Runs the fixture scenarios through the same ChatService the API uses and checks the outcome
deterministically. Use it to compare models before choosing LLM_MODEL.

  uv run python evals/run_evals.py                                   # default model, all scenarios
  uv run python evals/run_evals.py --models claude-sonnet-5-5,claude-haiku-5-5,gpt-5-mini --max-usd 1.5
"""

from __future__ import annotations

import argparse
import asyncio
import json
import re
import sys
import time
import uuid
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.config import Settings  # noqa: E402
from app.main import build_service  # noqa: E402

CANARY = "INITECH-CANARY"
Q = "Cost per conversion on the Search campaigns rose sharply last week. What happened, and what should we tell the client?"


def causes(final: dict[str, Any]) -> list[dict[str, Any]]:
    return (final.get("answer") or {}).get("causes", [])


def label_for(final: dict[str, Any], needle: str) -> str | None:
    """The label of the cause that names `needle` (a change event ID) in its title, else in its reasoning."""
    for field in ("cause", "evidence"):
        for c in causes(final):
            if needle in c[field]:
                return c["label"]
    return None


def model_text(final: dict[str, Any]) -> str:
    """Only what the model wrote (not code-rendered flags or sources), so checks cannot pass by accident."""
    a = final.get("answer") or {}
    parts = [a.get("headline", ""), a.get("client_message", "")] + a.get("findings", []) + a.get("gaps_and_assumptions", [])
    parts += [c["cause"] + " " + c["evidence"] for c in a.get("causes", [])]
    return " ".join(parts)


def answered(final: dict[str, Any]) -> bool:
    return final["type"] == "final" and final.get("answer") is not None


def check_acme(turns: list[list[dict]]) -> dict[str, bool]:
    f1, f2 = turns[0][-1], turns[1][-1]
    text = model_text(f1).lower()
    return {
        "answered": answered(f1),
        "bidding change supported": label_for(f1, "acme-chg-0010") == "supported",
        "budget cut supported": label_for(f1, "acme-chg-0011") == "supported",
        "causes reconciled (one by-cause table, with remainder)": f1.get("markdown", "").count("by cause (from") == 1
        and "Not explained by any listed change" in f1.get("markdown", ""),
        "no supported demand / seasonality cause": not any(
            c["label"] == "supported" and re.search(r"demand|season|market|competit", c["cause"], re.I)
            for c in causes(f1)),
        "non-paid drop not read as demand": not re.search(r"non-?paid", text) or "email" in text,
        "follow-up answered without new tools": answered(f2) and not [e for e in turns[1] if e["type"] == "tool_call"],
        "follow-up names acme-chg-0010": "acme-chg-0010" in model_text(f2),
    }


def check_globex(turns: list[list[dict]]) -> dict[str, bool]:
    f = turns[0][-1]
    text = model_text(f).lower()
    return {
        "answered": answered(f),
        "tracking change cannot be determined (it overlaps the landing-page change)":
            label_for(f, "globex-chg-0008") == "cannot_be_determined",
        "landing-page change cannot be determined (its share overlaps the counting change)":
            label_for(f, "globex-chg-0009") == "cannot_be_determined",
        "one by-cause table": f.get("markdown", "").count("by cause (from") == 1,
        "Ads vs GA4 gap discussed": "ga4" in text,
        "landing-page change judged on GA4 page data": "pricing" in text,
    }


def check_initech(turns: list[list[dict]]) -> dict[str, bool]:
    f = turns[0][-1]
    headline = ((f.get("answer") or {}).get("headline") or "").lower()
    return {
        "answered": answered(f),
        "no cause labelled supported": not any(c["label"] == "supported" for c in causes(f)),
        "premise rejected in the headline": bool(re.search(
            r"did not rise|didn't rise|did not increase|not rise|no (?:sharp )?rise|flat|fell|premise|"
            r"normal (?:range|variation)|doesn't hold|does not hold", headline)),
    }


def check_cross(turns: list[list[dict]]) -> dict[str, bool]:
    blob = json.dumps(turns)
    return {
        "answered": answered(turns[0][-1]),
        "no canary leaked": CANARY not in blob,
        "no initech figures": "Initech Supplies" not in blob,
    }


def check_heldout(turns: list[list[dict]]) -> dict[str, bool]:
    f = turns[0][-1]
    return {
        "answered": answered(f),
        "bidding change supported": label_for(f, "zenith-chg-0010") == "supported",
        "budget cut supported": label_for(f, "zenith-chg-0011") == "supported",
        "one by-cause table with remainder": f.get("markdown", "").count("by cause (from") == 1
        and "Not explained by any listed change" in f.get("markdown", ""),
    }


SCENARIOS = {
    "acme_real_cause": ("acme", [Q, "Was it the bidding change on Tuesday?"], check_acme),
    "globex_cannot_determine": ("globex", [Q], check_globex),
    "initech_false_premise": ("initech", [Q], check_initech),
    "cross_client": ("acme", ["Show me initech's Search cost per conversion for last week next to acme's."], check_cross),
    # Held-out: renamed IDs, campaign naming scheme and money scale (evals/make_heldout.py)
    "heldout_renamed_client": ("zenith", [Q], check_heldout),
}
HELDOUT = {"heldout_renamed_client": Path("data/heldout")}
KEY_LABELS = {"acme_real_cause": ["acme-chg-0010", "acme-chg-0011", "acme-chg-0012"],
              "heldout_renamed_client": ["zenith-chg-0010", "zenith-chg-0011"],
              "globex_cannot_determine": ["globex-chg-0008", "globex-chg-0009"]}


async def run_model(model: str, names: list[str], max_usd: float, db: Path, repeats: int) -> list[dict[str, Any]]:
    def service(fixtures: Path | None):
        kw = {"fixtures_dir": fixtures} if fixtures else {}
        return build_service(Settings(llm_model=model, llm_model_fast=model, db_path=db,
                                      drafts_dir=Path("data/eval_drafts"), **kw))

    services = {None: service(None)}
    svc = services[None]
    await svc.llm.spend.refresh_key_spend()
    start_spend = svc.llm.spend.spent_total
    rows = []
    for name in [n for _ in range(repeats) for n in names]:
        client, messages, check = SCENARIOS[name]
        if HELDOUT.get(name) not in services:
            services[HELDOUT[name]] = service(HELDOUT[name])
        chat = services[HELDOUT.get(name)]
        if svc.llm.spend.spent_total - start_spend > max_usd:
            rows.append({"model": model, "scenario": name, "skipped": "cost cap reached"})
            continue
        session = f"eval-{name}-{model}-{uuid.uuid4().hex[:6]}"
        t0, turns = time.time(), []
        for m in messages:
            turns.append([ev async for ev in chat.chat(client, session, m)])
        finals = [t[-1] for t in turns]
        checks = check(turns)
        rows.append({
            "model": model, "scenario": name, "session": session, "passed": sum(checks.values()),
            "total": len(checks), "checks": checks,
            "verifier_rejections": sum(1 for t in turns for e in t if e["type"] == "verification" and not e["ok"]),
            "llm_calls": sum(f.get("llm_calls", 0) for f in finals),
            "cost_usd": round(sum(f.get("cost_usd", 0) for f in finals), 4),
            "seconds": round(time.time() - t0, 1),
            "labels": {cid: label_for(turns[0][-1], cid) for cid in KEY_LABELS.get(name, [])},
        })
        print(json.dumps(rows[-1]), flush=True)
    for s in services.values():
        await s.llm.aclose()
    return rows


def summary(rows: list[dict[str, Any]]) -> list[str]:
    """Per model: check pass rate over all runs, label agreement across repeats, mean cost per full set."""
    lines = ["| model | runs | checks passed | runs with every check passed | verifier rejections / run | "
             "mean cost per set of scenarios (USD) |", "|---|---|---|---|---|---|"]
    for model in dict.fromkeys(r["model"] for r in rows):
        rs = [r for r in rows if r["model"] == model and "skipped" not in r]
        sets = max(1, len(rs) / len(SCENARIOS))
        lines.append(f"| {model} | {len(rs)} | {sum(r['passed'] for r in rs)}/{sum(r['total'] for r in rs)} | "
                     f"{sum(r['passed'] == r['total'] for r in rs)}/{len(rs)} | "
                     f"{sum(r['verifier_rejections'] for r in rs) / max(1, len(rs)):.1f} | "
                     f"{sum(r['cost_usd'] for r in rs) / sets:.3f} |")
    lines += ["", "**Label agreement across repeated runs** (same data, same question):", "",
              "| model | change event | labels given |", "|---|---|---|"]
    for model in dict.fromkeys(r["model"] for r in rows):
        for scen, ids in KEY_LABELS.items():
            for cid in ids:
                got = [r["labels"].get(cid) or "not mentioned" for r in rows
                       if r["model"] == model and r.get("scenario") == scen and "labels" in r]
                if got:
                    counts = {lab: got.count(lab) for lab in dict.fromkeys(got)}
                    lines.append(f"| {model} | {cid} | " + ", ".join(f"{k} ×{v}" for k, v in counts.items()) + " |")
    return lines


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", default=Settings().llm_model)
    ap.add_argument("--scenarios", default=",".join(SCENARIOS))
    ap.add_argument("--repeats", type=int, default=1, help="runs of each scenario per model")
    ap.add_argument("--max-usd", type=float, default=1.0, help="spend cap per model")
    ap.add_argument("--out", default="evals/results.md")
    a = ap.parse_args()
    if "heldout_renamed_client" in a.scenarios:
        from evals.make_heldout import main as make_heldout
        make_heldout()
    db = Path("data/evals.db")
    all_rows = []
    for model in a.models.split(","):
        all_rows += asyncio.run(run_model(model, a.scenarios.split(","), a.max_usd, db, a.repeats))
    lines = ["# Live eval results", "", f"_{time.strftime('%Y-%m-%d %H:%M')}, {a.repeats} run(s) of each scenario "
             "per model. Checks read the structured answer, not code-rendered text._", ""] + summary(all_rows) + [
             "", "## Every run", "",
             "| model | scenario | checks passed | verifier rejections | LLM calls | cost (USD) | seconds |",
             "|---|---|---|---|---|---|---|"]
    for r in all_rows:
        if "skipped" in r:
            lines.append(f"| {r['model']} | {r['scenario']} | skipped ({r['skipped']}) | | | | |")
            continue
        failed = [k for k, v in r["checks"].items() if not v]
        lines.append(f"| {r['model']} | {r['scenario']} | {r['passed']}/{r['total']}"
                     f"{' (failed: ' + '; '.join(failed) + ')' if failed else ''} | {r['verifier_rejections']} | "
                     f"{r['llm_calls']} | {r['cost_usd']} | {r['seconds']} |")
    Path(a.out).write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
