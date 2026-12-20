"""Ramadan effect in Muslim-majority country ETFs.

Paper: Sonjaya, A. R. and Wahyudi, I. (2016), "The Ramadan effect: Illusion or
reality?", Arab Economic and Business Journal. doi:10.1016/j.aebj.2016.03.001

Rules (meta.json "rules"):
1. Hard-code the Gregorian start and end dates of Ramadan: 2018-05-16 to
   2018-06-14; 2019-05-06 to 2019-06-03; 2020-04-24 to 2020-05-23; 2021-04-13
   to 2021-05-12; 2022-04-02 to 2022-05-01; 2023-03-22 to 2023-04-20;
   2024-03-11 to 2024-04-09; 2025-03-01 to 2025-03-29; 2026-02-18 to 2026-03-19.
2. On each daily decision date d, the target is long if d is on or after the
   last session before the Ramadan start date and strictly before the last
   session on or before the Ramadan end date.
3. While long, hold equal weights of 1/N across the ETFs that have a price on
   that date (N up to 6), with a total of 100% NAV. Never use leverage or shorts.
4. Otherwise hold 100% cash (all weights 0).
5. The position is therefore in the market for roughly one month a year, about
   92% of the time in cash. Trades execute at the next session's close under
   the engine's standard timing.

Implementation notes
* "Last session before start" is the last weekday strictly before the start
  date; "last session on or before end" is the last weekday on or before the
  end date. The engine gives no forward calendar, so weekdays stand in for NYSE
  sessions; for every listed Ramadan none of these weekdays is an NYSE holiday,
  so the result equals the NYSE-session reading. Because d is always a session,
  "d on or after the entry session" is simply d >= that date.
* ETFs with a missing or non-positive price on d are excluded and the basket is
  renormalised over the remaining ones.
* Entry/exit style: the basket is set at entry and then left to drift (return
  None) while long; it is re-sent only if the held set differs from the
  priced set. Outside the window, positions are closed once, then None.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

RAMADAN = [
    ("2018-05-16", "2018-06-14"),
    ("2019-05-06", "2019-06-03"),
    ("2020-04-24", "2020-05-23"),
    ("2021-04-13", "2021-05-12"),
    ("2022-04-02", "2022-05-01"),
    ("2023-03-22", "2023-04-20"),
    ("2024-03-11", "2024-04-09"),
    ("2025-03-01", "2025-03-29"),
    ("2026-02-18", "2026-03-19"),
]


def _last_weekday_on_or_before(day: pd.Timestamp) -> pd.Timestamp:
    while day.day_of_week >= 5:
        day = day - pd.Timedelta(days=1)
    return day


def _windows() -> list[tuple[pd.Timestamp, pd.Timestamp]]:
    out = []
    for start, end in RAMADAN:
        entry = _last_weekday_on_or_before(pd.Timestamp(start) - pd.Timedelta(days=1))
        exit_ = _last_weekday_on_or_before(pd.Timestamp(end))
        out.append((entry, exit_))
    return out


WINDOWS = _windows()


class Strategy(BaseStrategy):
    universe = ["EWM", "EIDO", "TUR", "UAE", "QAT", "KSA"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        d = pd.Timestamp(ctx.date.date())
        long_now = any(entry <= d < exit_ for entry, exit_ in WINDOWS)
        held = {t for t, w in ctx.holdings.items() if w != 0.0}

        if not long_now:
            return {} if held else None

        last = prices.iloc[-1]
        available = [
            t for t in self.universe
            if t in last.index and not math.isnan(float(last[t])) and float(last[t]) > 0.0
        ]
        if not available:
            return {} if held else None
        if held == set(available):
            return None
        w = 1.0 / len(available)
        return {t: (w if t in available else 0.0) for t in self.universe}
