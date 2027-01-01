"""Day-of-the-week timing on commodity and Treasury futures.

Paper: Darrat, A. F. (2013), "Seasonal Anomalies: A Closer Look at the
Johannesburg Stock Exchange", Contemporary Management Research 9(2), 155-168.
doi:10.7903/cmr.10629

Rules (meta.json "rules"):
1. Trade five futures, GC=F, CL=F, HG=F, ZC=F and ZN=F, each with a notional
   weight of +20% of NAV when invested, for 100% gross long exposure (our choice
   of markets and weights).
2. Treat Monday and Tuesday as the buying days, because their returns are the
   weak ones: hold no position over the close-to-close returns of Monday and
   Tuesday sessions, and be long over the returns of Wednesday, Thursday and
   Friday sessions.
3. In a normal week this means buying at Tuesday's close and selling at Friday's
   close (our choice of the exact entry and exit days). Because a decision on
   session t trades at the close of session t+1 and first earns the return of
   session t+2, on each session t be long if the second NYSE session after t
   falls on a Wednesday, Thursday or Friday, and flat otherwise. Holidays are
   handled by the actual weekday of that session.
4. On every session t on which the target is long, including while the position
   is already open, return +20% for each of the five futures, so the basket is
   rebalanced daily back to equal weights (our choice). When the target is flat,
   set all weights to zero. Capital not invested earns nothing. The strategy is
   expected to be out of the market about 40% of sessions.

Implementation notes
* The second session after t comes from the published NYSE holiday calendar,
  computed by rule, so no later price data is needed. The holidays are New
  Year's Day (a Sunday holiday moves to Monday; a Saturday one is not observed),
  Martin Luther King Day, Presidents' Day, Good Friday, Memorial Day, Juneteenth
  (from 2022), Independence Day, Labor Day, Thanksgiving and Christmas.
  Juneteenth, Independence Day and Christmas move to Friday from a Saturday and
  to Monday from a Sunday. Unscheduled closures are ignored.
* A market with no price on t gets zero weight; its slice is not redistributed.
* Only the latest row of prices is used, so lookback is 1.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SLICE = 0.20
SESSIONS_AHEAD = 2
LONG_WEEKDAYS = (2, 3, 4)  # Wednesday, Thursday, Friday (Monday = 0)
JUNETEENTH_FIRST_YEAR = 2022


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> pd.Timestamp:
    first = pd.Timestamp(year=year, month=month, day=1)
    offset = (weekday - first.weekday()) % 7 + 7 * (n - 1)
    return first + pd.Timedelta(days=offset)


def _easter_sunday(year: int) -> pd.Timestamp:
    """Gregorian Easter (anonymous algorithm)."""
    a = year % 19
    b, c = divmod(year, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    ell = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * ell) // 451
    month, day = divmod(h + ell - 7 * m + 114, 31)
    return pd.Timestamp(year=year, month=month, day=day + 1)


def _observed(holiday: pd.Timestamp) -> pd.Timestamp:
    """Move a Saturday holiday to Friday and a Sunday holiday to Monday."""
    if holiday.weekday() == 5:
        return holiday - pd.Timedelta(days=1)
    if holiday.weekday() == 6:
        return holiday + pd.Timedelta(days=1)
    return holiday


def _nyse_holidays(year: int) -> set[pd.Timestamp]:
    new_year = pd.Timestamp(year=year, month=1, day=1)
    if new_year.weekday() == 6:
        new_year = new_year + pd.Timedelta(days=1)
    may_end = pd.Timestamp(year=year, month=5, day=31)
    holidays = {
        new_year,  # a Saturday date is a weekend anyway and is not moved
        _nth_weekday(year, 1, 0, 3),  # Martin Luther King Day
        _nth_weekday(year, 2, 0, 3),  # Presidents' Day
        _easter_sunday(year) - pd.Timedelta(days=2),  # Good Friday
        may_end - pd.Timedelta(days=may_end.weekday()),  # Memorial Day
        _observed(pd.Timestamp(year=year, month=7, day=4)),
        _nth_weekday(year, 9, 0, 1),  # Labor Day
        _nth_weekday(year, 11, 3, 4),  # Thanksgiving
        _observed(pd.Timestamp(year=year, month=12, day=25)),
    }
    if year >= JUNETEENTH_FIRST_YEAR:
        holidays.add(_observed(pd.Timestamp(year=year, month=6, day=19)))
    return holidays


def _next_session(day: pd.Timestamp) -> pd.Timestamp:
    nxt = day + pd.Timedelta(days=1)
    while nxt.weekday() >= 5 or nxt in _nyse_holidays(nxt.year):
        nxt = nxt + pd.Timedelta(days=1)
    return nxt


class Strategy(BaseStrategy):
    universe = ["GC=F", "CL=F", "HG=F", "ZC=F", "ZN=F"]
    rebalance = "D"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target_day = ctx.date.normalize()
        for _ in range(SESSIONS_AHEAD):
            target_day = _next_session(target_day)

        if target_day.weekday() not in LONG_WEEKDAYS:
            return {t: 0.0 for t in self.universe}

        close = prices.iloc[-1]
        return {t: (SLICE if pd.notna(close[t]) else 0.0) for t in self.universe}
