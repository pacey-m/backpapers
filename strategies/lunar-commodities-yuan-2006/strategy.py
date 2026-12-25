"""Lunar cycle on commodity futures.

Paper: Yuan, K., Zheng, L. and Zhu, Q. (2006), "Are investors moonstruck? Lunar
phases and stock returns", Journal of Empirical Finance 13(1), 1-23.
doi:10.1016/j.jempfin.2005.06.001
(The paper studies stock indices. Applying it to commodity futures is an
extension, not a result of the paper.)

Rules (meta.json "rules"):
1. Moon age of a calendar date d: take d at 12:00 UTC, subtract the reference
   new moon of 2000-01-06 18:14 UTC, express the difference in days, and take it
   modulo the mean synodic month of 29.530588853 days.
2. A date belongs to the full-moon period if its moon age is within 7.5 days of
   half a synodic month (14.765294 days). All other dates belong to the new-moon
   period. This is the 15-day full-moon window, with the rest of the cycle
   counted as new moon.
3. Decisions are made every session. Because a trade decided at the close of
   session t is executed at the close of t+1, the position chosen at t is set by
   the phase of the date two weekdays (Monday to Friday) after t, which is the
   first day whose return it earns. Exchange holidays are ignored in this date
   calculation.
4. If that date is in the new-moon period, the side is long. If it is in the
   full-moon period, the side is short.
5. The basket is equal-weighted with gross exposure of 100% of NAV: each of the
   N futures with a price available on the decision date gets +1/N when long and
   -1/N when short (+10% or -10% each when all ten are available).
6. New target weights are set only on the first decision and when the side
   differs from that of the current positions. On all other sessions the
   positions are left unchanged.
7. The strategy is always in the market, long about half the time and short
   about half the time, switching roughly twice per lunar month.

Implementation notes
* "Two weekdays after t" is t + pandas BDay(2), taken at 12:00.
* All timestamps are timezone-naive and read as UTC.
* The current side is the sign of the sum of the current weights. With no
  positions (the first decision), the targets are set.
* A future is available when its close on the decision date is not NaN. If none
  is available, nothing is held.
* No price history is needed, so lookback is 1.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

REFERENCE_NEW_MOON = pd.Timestamp("2000-01-06 18:14")
SYNODIC_MONTH = 29.530588853
FULL_MOON_HALF_WIDTH = 7.5
WEEKDAYS_AHEAD = 2
GROSS = 1.0


class Strategy(BaseStrategy):
    universe = [
        "GC=F", "SI=F", "HG=F", "CL=F", "NG=F",
        "ZC=F", "ZS=F", "ZW=F", "LE=F", "HE=F",
    ]
    rebalance = "D"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        target = (ctx.date + pd.offsets.BDay(WEEKDAYS_AHEAD)).normalize() + pd.Timedelta(hours=12)
        age = ((target - REFERENCE_NEW_MOON) / pd.Timedelta(days=1)) % SYNODIC_MONTH
        full_moon = abs(age - SYNODIC_MONTH / 2.0) <= FULL_MOON_HALF_WIDTH
        side = -1.0 if full_moon else 1.0

        current = sum(ctx.holdings.values())
        if current * side > 0.0:
            return None

        close = prices.iloc[-1]
        available = [t for t in self.universe if t in close.index and pd.notna(close[t])]
        if not available:
            return {}
        weight = side * GROSS / len(available)
        return {t: float(weight) for t in available}
