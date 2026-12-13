"""Command-line chat client for POST /chat (streams progress; optional transcript saving).

Examples:
  uv run python scripts/chat.py --client acme --session s-1 "What happened to Search CPA last week?"
  uv run python scripts/chat.py --client acme --session s-1            # interactive
  uv run python scripts/chat.py --client acme --session s-1 --save transcripts/acme.md "..."
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import httpx


def stream(base: str, client: str, session: str, message: str, quiet: bool = False) -> dict | None:
    final = None
    with httpx.stream("POST", f"{base}/chat", json={"client_id": client, "session_id": session, "message": message},
                      timeout=httpx.Timeout(600, connect=10)) as r:
        if r.status_code != 200:
            r.read()
            print(f"HTTP {r.status_code}: {r.text}", file=sys.stderr)
            return None
        for line in r.iter_lines():
            if not line.startswith("data: "):
                continue
            ev = json.loads(line[6:])
            t = ev["type"]
            if quiet:
                pass
            elif t == "status":
                print(f"  · {ev['message']}", file=sys.stderr)
            elif t == "tool_call":
                print(f"  → {ev['tool']} {json.dumps(ev['args'])[:200]}", file=sys.stderr)
            elif t == "tool_result":
                print(f"    ← {ev['summary']}", file=sys.stderr)
            elif t == "verification":
                print(f"  {'✓' if ev['ok'] else '✗'} verification attempt {ev['attempt']}", file=sys.stderr)
                for p in ev["problems"]:
                    print(f"      caught: {p}", file=sys.stderr)
            elif t in ("interrupted", "error"):
                print(f"  ! {ev['message']}", file=sys.stderr)
            if t == "final":
                final = ev
                print(ev["markdown"])
                print(f"\n[{ev['llm_calls']} LLM calls, ${ev['cost_usd']}, model {ev['model']}]", file=sys.stderr)
    return final


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base", default="http://localhost:8080")
    ap.add_argument("--client", required=True)
    ap.add_argument("--session", required=True)
    ap.add_argument("--save", help="write the session transcript (Markdown) to this path afterwards")
    ap.add_argument("message", nargs="*")
    a = ap.parse_args()
    if a.message:
        stream(a.base, a.client, a.session, " ".join(a.message))
    else:
        print(f"Session {a.session} for client {a.client}. Empty line to quit.", file=sys.stderr)
        while True:
            try:
                msg = input("> ").strip()
            except EOFError:
                break
            if not msg:
                break
            stream(a.base, a.client, a.session, msg)
    if a.save:
        t = httpx.get(f"{a.base}/sessions/{a.session}/transcript", params={"client_id": a.client}, timeout=30)
        t.raise_for_status()
        Path(a.save).parent.mkdir(parents=True, exist_ok=True)
        Path(a.save).write_text(t.text, encoding="utf-8")
        print(f"transcript saved to {a.save}", file=sys.stderr)


if __name__ == "__main__":
    main()
