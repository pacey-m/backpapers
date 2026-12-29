"""Turn-of-the-month window on non-equity futures.

Paper: Roup, A. (2026), "The Turn of the Month Is at the End of the Month in
Jakarta: Calendar Premia in Southeast Asian Equity Markets, Their Anatomy and
Decay, 2000-2026", Zenodo. doi:10.5281/zenodo.24680410

Rules (meta.json "rules"):
1. Trade twelve front-month futures: ZN=F, ZB=F, GC=F, SI=F, HG=F, CL=F, ZC=F,
   ZS=F, LE=F, 6E=F, 6J=F and 6A=F (the choice of markets is ours; the paper
   tests equities only).
2. The window is four sessions per month: the last trading session of a month
   and the first three trading sessions of the following month, counted on the
   NYSE calendar. A daily return belongs to the session on whose close it is
   earned.
3. The position must earn exactly the returns of the window sessions, so it is
   bought at the close of the session before the month's last session and sold
   at the close of the third session of the next month. Decide daily: on session
   t, the target is 'in' if the second session after t (t+2) is a window
   session, because the order fills at the close of t+1. Future session dates
   come from the exchange holiday calendar, never from prices.
4. When in, hold every one of the twelve futures long at a notional weight of
   1/12 of NAV (equal weighting is our choice), for a gross exposure of 100%.
   When out, all weights are zero and the capital sits in cash earning nothing.
5. Trade only on entry and exit, one purchase and one sale per market per month;
   between them return 'no change'. The strategy is expected to be out of the
   markets about 80% of the time.

Implementation notes
* The NYSE calendar is built from the holiday rules for the decision date's year
  and the following year, plus the one-off closures of 2018-12-05 and
  2025-01-09.
* Entry happens when the target is 'in' and nothing is held; exit when the target
  is 'out' and something is held. A first decision that falls inside the window
  therefore enters immediately.
* A future with no price on the decision date gets weight zero; its 1/12 is not
  redistributed, and it is not added later in the same window.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

FUTURES = [
    "ZN=F", "ZB=F", "GC=F", "SI=F", "HG=F", "CL=F",
    "ZC=F", "ZS=F", "LE=F", "6E=F", "6J=F", "6A=F",
]
SLICE = 1.0 / 12.0
ENTRY_LEAD = 2           # the target session is t+2
FIRST_SESSIONS = 3       # window sessions at the start of a month
JUNETEENTH_FROM = 2022
ONE_OFF_CLOSURES = [pd.Timestamp("2018-12-05"), pd.Timestamp("2025-01-09")]


def _easter(year: int) -> pd.Timestamp:
    """Gregorian Easter Sunday (anonymous algorithm)."""
    a = year % 19
    b, c = divmod(year, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    el = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * el) // 451
    month, day = divmod(h + el - 7 * m + 114, 31)
    return pd.Timestamp(year=year, month=month, day=day + 1)


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> pd.Timestamp:
    """The n-th given weekday (Monday = 0) of a month."""
    first = pd.Timestamp(year=year, month=month, day=1)
    offset = (weekday - first.day_of_week) % 7 + 7 * (n - 1)
    return first + pd.Timedelta(days=offset)


def _observed(day: pd.Timestamp) -> pd.Timestamp:
    """Saturday holidays move to Friday, Sunday holidays to Monday."""
    if day.day_of_week == 5:
        return day - pd.Timedelta(days=1)
    if day.day_of_week == 6:
        return day + pd.Timedelta(days=1)
    return day


def _holidays(year: int) -> list[pd.Timestamp]:
    """Regular NYSE full-day holidays of one year."""
    may_end = pd.Timestamp(year=year, month=5, day=31)
    days = [
        _nth_weekday(year, 1, 0, 3),                           # Martin Luther King Day
        _nth_weekday(year, 2, 0, 3),                           # Presidents' Day
        _easter(year) - pd.Timedelta(days=2),                  # Good Friday
        may_end - pd.Timedelta(days=may_end.day_of_week),      # Memorial Day
        _observed(pd.Timestamp(year=year, month=7, day=4)),
        _nth_weekday(year, 9, 0, 1),                           # Labor Day
        _nth_weekday(year, 11, 3, 4),                          # Thanksgiving
        _observed(pd.Timestamp(year=year, month=12, day=25)),
    ]
    new_year = pd.Timestamp(year=year, month=1, day=1)
    if new_year.day_of_week != 5:  # no holiday when 1 January is a Saturday
        days.append(_observed(new_year))
    if year >= JUNETEENTH_FROM:
        days.append(_observed(pd.Timestamp(year=year, month=6, day=19)))
    return days


def _sessions(year: int) -> pd.DatetimeIndex:
    """NYSE sessions of ``year`` and the year after it."""
    weekdays = pd.bdate_range(start=f"{year}-01-01", end=f"{year + 1}-12-31")
    closed = _holidays(year) + _holidays(year + 1) + ONE_OFF_CLOSURES
    return weekdays[~weekdays.isin(closed)]


def _in_window(date: pd.Timestamp) -> bool:
    """True if the second session after ``date`` is a window session."""
    sessions = _sessions(date.year)
    target = sessions[sessions > date][ENTRY_LEAD - 1]
    month = sessions[(sessions.year == target.year) & (sessions.month == target.month)]
    position = int((month < target).sum())  # 0 = first session of the month
    return position < FIRST_SESSIONS or position == len(month) - 1


class Strategy(BaseStrategy):
    universe = list(FUTURES)
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        target_in = _in_window(ctx.date.normalize())
        held = len(ctx.holdings) > 0

        if target_in and not held:
            last = prices.iloc[-1]
            return {
                t: (SLICE if math.isfinite(float(last[t])) else 0.0)
                for t in self.universe
            }
        if not target_in and held:
            return {t: 0.0 for t in self.universe}
        return None
