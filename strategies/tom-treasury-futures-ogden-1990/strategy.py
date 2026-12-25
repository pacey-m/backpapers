"""Turn-of-the-month in US Treasury futures.

Paper: Ogden, J. P. (1990), "Turn-of-Month Evaluations of Liquid Profits and
Stock Returns: A Common Explanation for the Monthly and January Effects",
The Journal of Finance 45(4), 1259-1272. doi:10.1111/j.1540-6261.1990.tb02435.x
(Applying the paper's payment-flow idea to Treasury futures is an extension.)

Rules (meta.json "rules"):
1. The turn-of-month window consists of four NYSE sessions: the last session of
   a calendar month and the first three sessions of the following month.
2. Orders fill at the next session's close. So on each decision date d, look two
   NYSE sessions ahead (s = the second session after d), using the scheduled
   NYSE holiday calendar. The portfolio should be invested if s belongs to the
   window and flat if it does not.
3. Entry: on the decision date where s is the last session of a month (the
   portfolio is flat), set ZF=F, ZN=F and ZB=F to +1/3 of NAV each, for 100%
   total notional. The trade fills at the close of the second-to-last session of
   the month.
4. While s remains inside the window, return 'no change'; the positions are not
   rebalanced.
5. Exit: on the first decision date where s is no longer in the window (s is the
   fourth session of the new month), set all three weights to zero. The trade
   fills at the close of the third session of the month.
6. The position therefore earns the close-to-close returns of the last session of
   the month and the first three sessions of the next. It is flat for the rest of
   the month, about 80% of all sessions, and uninvested capital earns nothing.
7. The same rule applies in every month, including the turn from December to
   January. No monetary-policy filter is used.

Implementation notes
* The NYSE calendar is built from the scheduled holiday rules: weekends, New
  Year's Day (Monday if on Sunday, not observed if on Saturday), Martin Luther
  King Day, Presidents' Day, Good Friday, Memorial Day, Juneteenth (from 2022),
  Independence Day, Labor Day, Thanksgiving and Christmas. Juneteenth,
  Independence Day and Christmas move to Friday if on Saturday and to Monday if
  on Sunday. Unscheduled closures are not anticipated.
* Entry and exit depend on whether any of the three positions is held. If the
  first decision date already has s inside the window and the portfolio is flat,
  it enters then.
* Only the decision date is used; no price signal is involved.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKERS = ["ZF=F", "ZN=F", "ZB=F"]
WEIGHT = 1.0 / 3.0
SESSIONS_AHEAD = 2
FIRST_SESSIONS = 3
JUNETEENTH_FROM = 2022
ONE_DAY = pd.Timedelta(days=1)


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> pd.Timestamp:
    """The n-th given weekday (Monday = 0) of a month."""
    first = pd.Timestamp(year=year, month=month, day=1)
    offset = (weekday - first.day_of_week) % 7 + 7 * (n - 1)
    return first + pd.Timedelta(days=offset)


def _nearest_weekday(day: pd.Timestamp) -> pd.Timestamp:
    """Saturday holidays move to Friday, Sunday holidays to Monday."""
    if day.day_of_week == 5:
        return day - ONE_DAY
    if day.day_of_week == 6:
        return day + ONE_DAY
    return day


def _easter(year: int) -> pd.Timestamp:
    """Gregorian Easter Sunday."""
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


def _holidays(year: int) -> set[pd.Timestamp]:
    """Scheduled NYSE holidays of a year."""
    may_end = pd.Timestamp(year=year, month=5, day=31)
    days = {
        _nth_weekday(year, 1, 0, 3),                              # Martin Luther King Day
        _nth_weekday(year, 2, 0, 3),                              # Presidents' Day
        _easter(year) - pd.Timedelta(days=2),                     # Good Friday
        may_end - pd.Timedelta(days=may_end.day_of_week),         # Memorial Day
        _nearest_weekday(pd.Timestamp(year=year, month=7, day=4)),
        _nth_weekday(year, 9, 0, 1),                              # Labor Day
        _nth_weekday(year, 11, 3, 4),                             # Thanksgiving
        _nearest_weekday(pd.Timestamp(year=year, month=12, day=25)),
    }
    new_year = pd.Timestamp(year=year, month=1, day=1)
    if new_year.day_of_week == 6:
        days.add(new_year + ONE_DAY)
    elif new_year.day_of_week != 5:
        days.add(new_year)
    if year >= JUNETEENTH_FROM:
        days.add(_nearest_weekday(pd.Timestamp(year=year, month=6, day=19)))
    return days


def _next_session(day: pd.Timestamp) -> pd.Timestamp:
    """The first scheduled NYSE session after ``day``."""
    nxt = day + ONE_DAY
    while nxt.day_of_week >= 5 or nxt in _holidays(nxt.year):
        nxt = nxt + ONE_DAY
    return nxt


def _in_window(session: pd.Timestamp) -> bool:
    """True for the last session of a month and the first three of a month."""
    if _next_session(session).month != session.month:
        return True
    boundary = pd.Timestamp(year=session.year, month=session.month, day=1) - ONE_DAY
    for _ in range(FIRST_SESSIONS):
        boundary = _next_session(boundary)
    return session <= boundary


class Strategy(BaseStrategy):
    universe = ["ZF=F", "ZN=F", "ZB=F"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        target = ctx.date.normalize()
        for _ in range(SESSIONS_AHEAD):
            target = _next_session(target)

        invested = any(t in ctx.holdings for t in TICKERS)
        if _in_window(target):
            return None if invested else {t: WEIGHT for t in TICKERS}
        return {t: 0.0 for t in TICKERS} if invested else None
