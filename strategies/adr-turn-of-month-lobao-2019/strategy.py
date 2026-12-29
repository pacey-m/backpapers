"""Turn-of-the-month effect in ADRs, proxied by VEU.

Paper: Lobão, J. (2019), "Seasonal anomalies in the market for American
depository receipts", Journal of Economics, Finance and Administrative Science
24(48), 241-265. doi:10.1108/jefas-09-2018-0088

Rules (meta.json "rules"):
1. Trade one ETF, VEU, as a stand-in for the S&P ADR index, the first of the
   paper's four ADR series (our choice of proxy).
2. The turn-of-the-month window is the last NYSE session of each calendar month
   and the first three NYSE sessions of the following month. The position must
   earn the close-to-close returns of exactly these four sessions, with no trend
   filter, stop or volatility scaling.
3. Decide every session. An order decided on session d trades at the close of
   session d+1 and first earns the return of session d+2. So set VEU to 100% of
   NAV if session d+2 on the NYSE calendar is in the window, and to 0% otherwise.
   In practice this buys at the close of the second-to-last session of a month
   and sells at the close of the third session of the next month.
4. Outside the window the whole portfolio is in cash, with no short position
   (our choice). The strategy is expected to be out of the market about 80% of
   sessions.

Implementation notes
* Prices end at d, so sessions d+1 and d+2 come from a deterministic NYSE holiday
  calendar: weekends, New Year's Day (Sunday moves to Monday; a Saturday one is
  not observed on the Friday), Martin Luther King Day, Presidents' Day, Good
  Friday, Memorial Day, Juneteenth (from 2022), Independence Day, Labor Day,
  Thanksgiving and Christmas. Saturday Juneteenth, Independence Day and
  Christmas move to Friday, Sunday ones to Monday.
* The unscheduled closures of 2018-12-05 and 2025-01-09 are listed explicitly.
* Orders are sent only when the position has to be opened or closed; otherwise
  the method returns None (no change).
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "VEU"
FIRST_SESSIONS = 3
JUNETEENTH_FROM = 2022
UNSCHEDULED_CLOSURES = (pd.Timestamp("2018-12-05"), pd.Timestamp("2025-01-09"))
ONE_DAY = pd.Timedelta(days=1)
MONDAY, THURSDAY, SATURDAY, SUNDAY = 0, 3, 5, 6


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> pd.Timestamp:
    first = pd.Timestamp(year=year, month=month, day=1)
    offset = (weekday - first.day_of_week) % 7 + 7 * (n - 1)
    return first + pd.Timedelta(days=offset)


def _good_friday(year: int) -> pd.Timestamp:
    # Easter Sunday by the anonymous Gregorian algorithm, minus two days.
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
    return pd.Timestamp(year=year, month=month, day=day + 1) - 2 * ONE_DAY


def _observed(holiday: pd.Timestamp) -> pd.Timestamp:
    if holiday.day_of_week == SATURDAY:
        return holiday - ONE_DAY
    if holiday.day_of_week == SUNDAY:
        return holiday + ONE_DAY
    return holiday


def _holidays(year: int) -> set[pd.Timestamp]:
    new_year = pd.Timestamp(year=year, month=1, day=1)
    if new_year.day_of_week == SUNDAY:
        new_year = new_year + ONE_DAY
    may_end = pd.Timestamp(year=year, month=5, day=31)
    memorial = may_end - pd.Timedelta(days=(may_end.day_of_week - MONDAY) % 7)
    days = {
        new_year,
        _nth_weekday(year, 1, MONDAY, 3),
        _nth_weekday(year, 2, MONDAY, 3),
        _good_friday(year),
        memorial,
        _observed(pd.Timestamp(year=year, month=7, day=4)),
        _nth_weekday(year, 9, MONDAY, 1),
        _nth_weekday(year, 11, THURSDAY, 4),
        _observed(pd.Timestamp(year=year, month=12, day=25)),
    }
    if year >= JUNETEENTH_FROM:
        days.add(_observed(pd.Timestamp(year=year, month=6, day=19)))
    return days


def _is_session(day: pd.Timestamp) -> bool:
    if day.day_of_week >= SATURDAY or day in UNSCHEDULED_CLOSURES:
        return False
    return day not in _holidays(day.year)


def _next_session(day: pd.Timestamp) -> pd.Timestamp:
    following = day + ONE_DAY
    while not _is_session(following):
        following = following + ONE_DAY
    return following


def _in_window(session: pd.Timestamp) -> bool:
    if _next_session(session).month != session.month:
        return True
    day = pd.Timestamp(year=session.year, month=session.month, day=1)
    count = 0
    while day <= session:
        count += int(_is_session(day))
        day = day + ONE_DAY
    return count <= FIRST_SESSIONS


class Strategy(BaseStrategy):
    universe = ["VEU"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        second_ahead = _next_session(_next_session(ctx.date.normalize()))
        want_long = _in_window(second_ahead)
        is_long = ctx.holdings.get(TICKER, 0.0) > 0.0
        if want_long == is_long:
            return None
        return {TICKER: 1.0 if want_long else 0.0}
