"""Lunar cycle timing of global stock markets.

Paper: Yuan, K., Zheng, L. and Zhu, Q. (2006), "Are investors moonstruck? Lunar
phases and stock returns", Journal of Empirical Finance 13(1), 1-23.
doi:10.1016/j.jempfin.2005.06.001

Rules (meta.json "rules"):
1. Universe: the 21 country ETFs listed in instruments, each with the same
   absolute weight 1/N, where N is the number of them that have a price on the
   decision date.
2. Moon age of a calendar date: take 12:00 UTC on that date, subtract the
   reference new moon of 2000-01-06 18:14 UTC, express the difference in days,
   and take it modulo the mean synodic month of 29.530588853 days. Age 0 is a
   new moon and age 14.765294 is a full moon.
3. A date is in the full-moon window if the absolute difference between its moon
   age and 14.765294 is less than 7.382647 days (roughly the 15 days centred on
   the full moon). All other dates are in the new-moon window (roughly the 15
   days centred on the new moon).
4. Because an order decided at the close of t fills at the next session's close,
   on each daily decision date t classify the target date d, defined as the
   second Monday-to-Friday weekday after t (exchange holidays are ignored). This
   uses only the calendar, not future prices.
5. If d is in the new-moon window, the target is long: weight +1/N in every ETF
   (+100% of NAV in total).
6. If d is in the full-moon window, the target is short: weight -1/N in every
   ETF (-100% of NAV in total).
7. Trade only when the target side differs from the side currently held
   (including the first decision, which opens the position). On all other days
   return 'no change', so weights drift between switches.
8. The position switches side about twice per lunar month. Capital not used as
   margin earns nothing.

Implementation notes
* Both timestamps in the moon age are UTC, so they are handled as naive
  timestamps.
* The side currently held is the sign of the net weight in ctx.holdings. With no
  position, the target side is opened.
* While the side is unchanged nothing is traded, even if weights have drifted.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

REFERENCE_NEW_MOON = pd.Timestamp("2000-01-06 18:14")
SYNODIC_MONTH = 29.530588853
FULL_MOON_AGE = 14.765294
HALF_WINDOW = 7.382647
WEEKDAYS_AHEAD = 2
SECONDS_PER_DAY = 86400.0


def target_date(date: pd.Timestamp) -> pd.Timestamp:
    """The second Monday-to-Friday weekday after ``date``."""
    day = date
    counted = 0
    while counted < WEEKDAYS_AHEAD:
        day = day + pd.Timedelta(days=1)
        if day.day_of_week < 5:
            counted += 1
    return day


def moon_age(date: pd.Timestamp) -> float:
    """Days since the last mean new moon, at 12:00 UTC on ``date``."""
    noon = pd.Timestamp(year=date.year, month=date.month, day=date.day, hour=12)
    days = (noon - REFERENCE_NEW_MOON).total_seconds() / SECONDS_PER_DAY
    return days % SYNODIC_MONTH


class Strategy(BaseStrategy):
    universe = [
        "SPY", "EWC", "EWU", "EWG", "EWQ", "EWI", "EWP",
        "EWN", "EWD", "EWL", "EWJ", "EWA", "EWH", "EWS",
        "EWY", "EWT", "FXI", "INDA", "EWZ", "EWW", "EZA",
    ]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        full_moon = abs(moon_age(target_date(ctx.date)) - FULL_MOON_AGE) < HALF_WINDOW
        side = -1.0 if full_moon else 1.0

        held = sum(ctx.holdings.values())
        if held * side > 0.0:
            return None

        last = prices.iloc[-1]
        priced = [t for t in self.universe if pd.notna(last[t])]
        if not priced:
            return None
        weight = side / len(priced)
        return {t: weight for t in priced}
