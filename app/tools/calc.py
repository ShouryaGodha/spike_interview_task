"""Pure arithmetic used by the tools. Exact Decimal maths, no I/O; unit-tested independently."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal, localcontext

ZERO = Decimal(0)
HALF = Decimal("0.5")


def div(n: Decimal | int | None, d: Decimal | int | None) -> Decimal | None:
    """n / d, or None when undefined (d is zero or missing)."""
    if n is None or d is None:
        return None
    d = Decimal(d)
    if d == 0:
        return None
    with localcontext() as ctx:
        ctx.prec = 34
        return Decimal(n) / d


def pct_change(a: Decimal | None, b: Decimal | None) -> Decimal | None:
    """Percentage change from a to b, in percent units (12.5 means +12.5%)."""
    if a is None or b is None or a == 0:
        return None
    return (Decimal(b) - Decimal(a)) / abs(Decimal(a)) * 100


def sub(a: Decimal | None, b: Decimal | None) -> Decimal | None:
    if a is None or b is None:
        return None
    return Decimal(b) - Decimal(a)


# ---- periods ------------------------------------------------------------------------------------
@dataclass(frozen=True)
class Period:
    start: date
    end: date

    @property
    def days(self) -> int:
        return (self.end - self.start).days + 1

    def label(self) -> str:
        return f"{self.start.isoformat()} to {self.end.isoformat()}"

    def short(self) -> str:
        return f"{self.start.isoformat()}..{self.end.isoformat()}"


def last_complete_week(data_end: date) -> Period:
    """Most recent complete Monday-Sunday week that ends on or before data_end."""
    end = data_end - timedelta(days=(data_end.weekday() + 1) % 7)  # Sunday on/before data_end
    return Period(end - timedelta(days=6), end)


def default_periods(data_end: date) -> tuple[Period, Period]:
    """(prior week, last week) per the task convention: weeks run Monday to Sunday."""
    last = last_complete_week(data_end)
    prior = Period(last.start - timedelta(days=7), last.start - timedelta(days=1))
    return prior, last


def complete_weeks(data_start: date, data_end: date) -> list[Period]:
    first_monday = data_start + timedelta(days=(7 - data_start.weekday()) % 7)
    weeks = []
    start = first_monday
    while start + timedelta(days=6) <= data_end:
        weeks.append(Period(start, start + timedelta(days=6)))
        start += timedelta(days=7)
    return weeks


# ---- decomposition ------------------------------------------------------------------------------
@dataclass
class SegmentContribution:
    segment: str
    num_a: Decimal
    num_b: Decimal
    den_a: Decimal
    den_b: Decimal
    num_part: Decimal  # contribution through the numerator (e.g. cost)
    den_part: Decimal  # contribution through the denominator (e.g. conversions)
    # optional factor split for cost-per-conversion style metrics (clicks x CPC, clicks x CVR)
    volume_part: Decimal | None = None
    price_part: Decimal | None = None  # CPC effect
    rate_part: Decimal | None = None  # CVR effect

    @property
    def total(self) -> Decimal:
        return self.num_part + self.den_part


@dataclass
class RatioDecomposition:
    value_a: Decimal | None
    value_b: Decimal | None
    change: Decimal | None
    segments: list[SegmentContribution]
    undefined_reason: str | None = None

    def sum_of_parts(self) -> Decimal:
        return sum((s.total for s in self.segments), ZERO)


def decompose_ratio(
    segments: dict[str, dict[str, Decimal]],
    *,
    with_factors: bool = False,
) -> RatioDecomposition:
    """Exact additive decomposition of the change in R = sum(N) / sum(D) across segments.

    Each segment s has N_a, N_b, D_a, D_b (and optionally clicks C_a, C_b for the factor split).
    contribution_s = dN_s * (1/D_A + 1/D_B)/2  -  dD_s * (N_A + N_B) / (2 * D_A * D_B)
    These sum to R_B - R_A exactly (algebraic identity), and stay defined when a segment has zero
    conversions or appears in only one period. The result approximates "how much smaller would the
    change have been had this segment not changed".

    Factor split (with_factors): N = C*CPC and D = C*CVR, split with midpoint (Bennet) weights,
    which is also exact: dN = dC*avg(CPC) + avg(C)*dCPC.
    """
    n_a = sum((v["num_a"] for v in segments.values()), ZERO)
    n_b = sum((v["num_b"] for v in segments.values()), ZERO)
    d_a = sum((v["den_a"] for v in segments.values()), ZERO)
    d_b = sum((v["den_b"] for v in segments.values()), ZERO)
    r_a, r_b = div(n_a, d_a), div(n_b, d_b)
    if r_a is None or r_b is None:
        return RatioDecomposition(r_a, r_b, None, [], "denominator is zero in at least one period")
    with localcontext() as ctx:
        ctx.prec = 34
        k_num = (1 / d_a + 1 / d_b) * HALF
        k_den = (n_a + n_b) * HALF / (d_a * d_b)
        out = []
        for name, v in segments.items():
            dn = v["num_b"] - v["num_a"]
            dd = v["den_b"] - v["den_a"]
            sc = SegmentContribution(
                segment=name, num_a=v["num_a"], num_b=v["num_b"], den_a=v["den_a"], den_b=v["den_b"],
                num_part=dn * k_num, den_part=-dd * k_den,
            )
            if with_factors and "clicks_a" in v:
                c_a, c_b = Decimal(v["clicks_a"]), Decimal(v["clicks_b"])
                if c_a > 0 and c_b > 0:
                    cpc_a, cpc_b = v["num_a"] / c_a, v["num_b"] / c_b
                    cvr_a, cvr_b = v["den_a"] / c_a, v["den_b"] / c_b
                    dc, c_avg = c_b - c_a, (c_a + c_b) * HALF
                    sc.volume_part = dc * (cpc_a + cpc_b) * HALF * k_num - dc * (cvr_a + cvr_b) * HALF * k_den
                    sc.price_part = c_avg * (cpc_b - cpc_a) * k_num
                    sc.rate_part = -c_avg * (cvr_b - cvr_a) * k_den
            out.append(sc)
    return RatioDecomposition(r_a, r_b, r_b - r_a, out)


def rounded_parts(parts: list[Decimal], total: Decimal, dp: int = 2) -> tuple[list[Decimal], Decimal, Decimal]:
    """Round each part and the total once; return (rounded parts, rounded total, rounding remainder).

    The remainder is shown as its own row so the displayed table adds up exactly.
    """
    from app.evidence import quantize

    rp = [quantize(p, dp) for p in parts]
    rt = quantize(total, dp)
    return rp, rt, rt - sum(rp, ZERO)
