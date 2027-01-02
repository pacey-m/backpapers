"""Tuesday-only overnight hold in small-cap growth.

Paper: Faria, F. A. de (2026), "Night Shift: Overnight Drift Anomaly in
Small-Cap ETFs", Zenodo. doi:10.5281/zenodo.20085878

Rules (meta.json "rules"):
1. Trade only IWO, long or in cash, with no VIX filter, other filter, stop or
   position scaling.
2. One minute before the close of a session, if the next NYSE session is a
   Tuesday (normally this is Monday's session, or Friday's when Monday is a
   holiday), set the IWO weight to 100% of NAV, which fills at that close. The
   night is dated by the session at whose open it ends.
3. At the close of every session set the IWO weight to 0, which fills at the
   next session's open, so the position is held only overnight and the capital
   is in cash during trading hours and on all other nights.
4. Only the night ending at a Tuesday open is traded: in a week where Tuesday is
   an NYSE holiday there is no trade. The strategy is therefore out of the
   market on roughly four nights in five.

Implementation notes
* "close-1" decides the entry and fills at today's close. "close" sets the
  weight to 0 and fills at the next session's open.
* On the other days the "close-1" decision returns 0, which trades nothing
  because the position is already closed.
* The next session comes from the published NYSE calendar, not from price rows.
  Only holidays that can fall on a Monday or Tuesday are listed, since no other
  closure changes whether the next session is a Tuesday.
* No price signal is used, so one bar of history is enough.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "IWO"
WEIGHT = 1.0
MONDAY = 0
TUESDAY = 1
SATURDAY = 5
JUNETEENTH_FIRST_YEAR = 2022


def _is_holiday(day: pd.Timestamp) -> bool:
    """NYSE holidays that can fall on a Monday or Tuesday."""
    month, dom = day.month, day.day
    monday = day.day_of_week == MONDAY
    if month == 1:  # New Year's Day, Martin Luther King Day
        return dom == 1 or (monday and (dom == 2 or 15 <= dom <= 21))
    if month == 2:  # Presidents' Day
        return monday and 15 <= dom <= 21
    if month == 5:  # Memorial Day
        return monday and dom >= 25
    if month == 6:  # Juneteenth
        return day.year >= JUNETEENTH_FIRST_YEAR and (dom == 19 or (monday and dom == 20))
    if month == 7:  # Independence Day
        return dom == 4 or (monday and dom == 5)
    if month == 9:  # Labor Day
        return monday and dom <= 7
    if month == 12:  # Christmas
        return dom == 25 or (monday and dom == 26)
    return False


def _next_session(date: pd.Timestamp) -> pd.Timestamp:
    day = date.normalize() + pd.Timedelta(days=1)
    while day.day_of_week >= SATURDAY or _is_holiday(day):
        day += pd.Timedelta(days=1)
    return day


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "I"
    decision_times = ["close-1", "close"]
    bar = "1Min"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if ctx.is_close:
            return {TICKER: 0.0}
        if _next_session(ctx.date).day_of_week == TUESDAY:
            return {TICKER: WEIGHT}
        return {TICKER: 0.0}
