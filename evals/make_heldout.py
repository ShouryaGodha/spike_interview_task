"""Build a held-out eval client the prompt, rules and checks were never tuned on.

It reuses acme's story (a bidding switch and a budget cut) but changes everything the agent could have
latched onto: client ID and row-ID prefixes, the client name, account IDs, the campaign naming scheme
("SEM | Brand | Core" instead of "Search - Brand") and the money scale (costs x 1.3). Expected labels are
therefore known: zenith-chg-0010 and zenith-chg-0011 supported.

  uv run python evals/make_heldout.py            # writes data/heldout/zenith/ (git-ignored)
"""

from __future__ import annotations

import json
from decimal import Decimal
from pathlib import Path

SRC = Path("fixtures/acme")
OUT = Path("data/heldout/zenith")
CAMPAIGNS = {"Search - Brand": "SEM | Brand | Core", "Search - Generic": "SEM | Generic | Core",
             "Search - Competitor": "SEM | Rivals | Core"}
TEXT = {"acme": "zenith", "Acme Outdoor Co": "Zenith Gear Ltd", "123-456-7890": "555-222-1111",
        "properties/410001": "properties/770007", **CAMPAIGNS}
MONEY = {"cost", "conversions_value", "purchase_revenue"}


def convert(value):
    if isinstance(value, dict):
        return {k: (str(Decimal(str(v)) * Decimal("1.3")) if k in MONEY and v is not None else convert(v))
                for k, v in value.items()}
    if isinstance(value, list):
        return [convert(v) for v in value]
    if isinstance(value, str):
        for old, new in TEXT.items():
            value = value.replace(old, new)
    return value


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for f in SRC.glob("*.json"):
        data = json.loads(f.read_text(), parse_float=Decimal)
        (OUT / f.name).write_text(json.dumps(convert(data), indent=1, default=str))
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
