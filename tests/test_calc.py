"""Decomposition maths: contributions always add up exactly; edge cases stay defined."""

from __future__ import annotations

import random
from datetime import date
from decimal import Decimal

from app.tools.calc import (
    Period,
    complete_weeks,
    decompose_ratio,
    default_periods,
    last_complete_week,
    rounded_parts,
)

D = Decimal


def _seg(na, nb, da, db, ca=None, cb=None):
    out = {"num_a": D(na), "num_b": D(nb), "den_a": D(da), "den_b": D(db)}
    if ca is not None:
        out |= {"clicks_a": D(ca), "clicks_b": D(cb)}
    return out


def test_contributions_sum_exactly_random():
    rng = random.Random(7)
    for _ in range(300):
        segs = {}
        for i in range(rng.randint(1, 8)):
            ca, cb = rng.randint(0, 500), rng.randint(0, 500)
            segs[f"s{i}"] = _seg(D(rng.randint(0, 100000)) / 100, D(rng.randint(0, 100000)) / 100,
                                 D(rng.randint(0, 5000)) / 100, D(rng.randint(0, 5000)) / 100, ca, cb)
        dec = decompose_ratio(segs, with_factors=True)
        if dec.change is None:
            continue
        assert abs(dec.sum_of_parts() - dec.change) < D("1e-20")
        for s in dec.segments:
            if s.volume_part is not None:
                assert abs(s.volume_part + s.price_part + s.rate_part - s.total) < D("1e-20")


def test_segment_present_in_one_period_and_zero_conversions():
    segs = {"new": _seg(0, 100, 0, 0), "old": _seg(200, 0, 10, 0), "steady": _seg(500, 520, 20, 18)}
    dec = decompose_ratio(segs)
    assert dec.change == D(620) / 18 - D(700) / 30
    assert abs(dec.sum_of_parts() - dec.change) < D("1e-20")


def test_zero_total_conversions_is_undefined():
    dec = decompose_ratio({"a": _seg(100, 100, 0, 5)})
    assert dec.change is None and "zero" in dec.undefined_reason


def test_brand_budget_cut_shows_up():
    """Brand loses volume at a low CPA: its contribution must be positive and large (acme pattern)."""
    segs = {"brand": _seg(1595, 1320, 331, 258), "generic": _seg(3334, 4066, 92, 75)}
    dec = decompose_ratio(segs)
    brand = next(s for s in dec.segments if s.segment == "brand")
    assert brand.total > D("1.5")


def test_rounded_parts_reconcile():
    parts, total, rem = rounded_parts([D("2.6049"), D("2.1551"), D("0.0849")], D("4.8449"))
    assert sum(parts) + rem == total


def test_periods():
    assert last_complete_week(date(2026, 12, 6)) == Period(date(2026, 11, 30), date(2026, 12, 6))
    assert last_complete_week(date(2026, 12, 9)) == Period(date(2026, 11, 30), date(2026, 12, 6))
    prior, last = default_periods(date(2026, 12, 6))
    assert prior == Period(date(2026, 11, 23), date(2026, 11, 29))
    weeks = complete_weeks(date(2026, 10, 12), date(2026, 12, 6))
    assert len(weeks) == 8 and weeks[0].start == date(2026, 10, 12)
