"""Pre-holiday effect in ADRs.

Paper: Lobão, J. (2019), "Seasonal anomalies in the market for American
depository receipts", Journal of Economics, Finance and Administrative Science
24(48), 241-265. doi:10.1108/jefas-09-2018-0088

Rules (meta.json "rules"):
1. The portfolio stands for the paper's four ADR indices in equal slices of 25%:
   the two broad ADR indices (S&P ADR and BNY Mellon ADR) are both held as VEU,
   the developed-market ADR index as EFA and the emerging-market ADR index as
   EEM. When invested, the weights are VEU 0.50, EFA 0.25, EEM 0.25 (equal
   weighting of the four indices is our choice).
2. A pre-holiday session is the last NYSE session before each of these eight US
   holidays, and only these: New Year's Day, Presidents' Day, Good Friday,
   Memorial Day, Independence Day, Labor Day, Thanksgiving Day and Christmas
   Day. Martin Luther King Day and Juneteenth are not signal holidays. All eight
   are traded, including those that were weak in the paper's holiday-by-holiday
   breakdown.
3. Holiday dates come from the standard NYSE calendar rules (our choice).
   Presidents' Day is the third Monday of February, Good Friday the Friday
   before Easter Sunday, Memorial Day the last Monday of May, Labor Day the
   first Monday of September and Thanksgiving the fourth Thursday of November.
   July 4 and December 25 are observed on the Friday before if they fall on a
   Saturday and on the Monday after if they fall on a Sunday. January 1 is
   observed on January 2 if it falls on a Sunday; if it falls on a Saturday the
   exchange does not close for it, and the pre-holiday session is Friday
   December 31.
4. The position earns exactly the close-to-close return of each pre-holiday
   session P. Because orders fill at the next session's close, on the decision
   date two sessions before P set the target to the invested weights (bought at
   the close of the session before P). On the decision date one session before P
   set all weights to zero (sold at the close of P). Upcoming sessions are
   counted from the NYSE calendar, which is known in advance.
5. On every other decision date all weights are zero and the capital stays in
   cash. There is no short position, filter or stop. The strategy holds the
   market for about 8 sessions a year and is out about 97% of the time.

Implementation notes
* The NYSE calendar is computed from the rules above (Easter by the Gregorian
  computus), never read from the price index. Martin Luther King Day and, from
  2022, Juneteenth are closures only: they are skipped when counting sessions
  but are not signals.
* A session is a pre-holiday session when one of the eight holidays falls
  between it and the next session. This also covers December 31 before a
  Saturday January 1.
* Unscheduled closures (for example 2018-12-05 and 2025-01-09) are not modelled.
* Prices are not used by the signal, so the lookback is minimal.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

INVESTED = {"VEU": 0.50, "EFA": 0.25, "EEM": 0.25}
FLAT = {"VEU": 0.0, "EFA": 0.0, "EEM": 0.0}

MONDAY = 0
THURSDAY = 3
SATURDAY = 5
SUNDAY = 6
JUNETEENTH_FIRST_YEAR = 2022
ONE_DAY = pd.Timedelta(days=1)


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> pd.Timestamp:
    first = pd.Timestamp(year=year, month=month, day=1)
    offset = (weekday - first.day_of_week) % 7 + 7 * (n - 1)
    return first + pd.Timedelta(days=offset)


def _last_monday_of_may(year: int) -> pd.Timestamp:
    last = pd.Timestamp(year=year, month=5, day=31)
    return last - pd.Timedelta(days=(last.day_of_week - MONDAY) % 7)


def _easter_sunday(year: int) -> pd.Timestamp:
    """Gregorian computus (anonymous algorithm)."""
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


def _observed(holiday: pd.Timestamp) -> pd.Timestamp:
    """Saturday moves to Friday, Sunday to Monday."""
    if holiday.day_of_week == SATURDAY:
        return holiday - ONE_DAY
    if holiday.day_of_week == SUNDAY:
        return holiday + ONE_DAY
    return holiday


def _signal_holidays(year: int) -> list[pd.Timestamp]:
    """The eight holidays whose preceding session is traded."""
    new_year = pd.Timestamp(year=year, month=1, day=1)
    # A Saturday January 1 is not moved: the exchange stays open on December 31.
    if new_year.day_of_week == SUNDAY:
        new_year = new_year + ONE_DAY
    return [
        new_year,
        _nth_weekday(year, 2, MONDAY, 3),                        # Presidents' Day
        _easter_sunday(year) - pd.Timedelta(days=2),             # Good Friday
        _last_monday_of_may(year),                               # Memorial Day
        _observed(pd.Timestamp(year=year, month=7, day=4)),      # Independence Day
        _nth_weekday(year, 9, MONDAY, 1),                        # Labor Day
        _nth_weekday(year, 11, THURSDAY, 4),                     # Thanksgiving
        _observed(pd.Timestamp(year=year, month=12, day=25)),    # Christmas
    ]


def _closures(year: int) -> list[pd.Timestamp]:
    """All scheduled weekday closures (signal holidays and the two others)."""
    closed = _signal_holidays(year)
    closed.append(_nth_weekday(year, 1, MONDAY, 3))              # Martin Luther King Day
    if year >= JUNETEENTH_FIRST_YEAR:
        closed.append(_observed(pd.Timestamp(year=year, month=6, day=19)))
    return closed


def _next_session(day: pd.Timestamp) -> pd.Timestamp:
    day = day + ONE_DAY
    while day.day_of_week >= SATURDAY or day in _closures(day.year):
        day = day + ONE_DAY
    return day


def _is_pre_holiday(session: pd.Timestamp) -> bool:
    following = _next_session(session)
    holidays = _signal_holidays(session.year) + _signal_holidays(following.year)
    return any(session < holiday < following for holiday in holidays)


class Strategy(BaseStrategy):
    universe = ["VEU", "EFA", "EEM"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        first = _next_session(ctx.date.normalize())
        second = _next_session(first)
        # Filled at the close of `first`, so the position earns the return of `second`.
        if _is_pre_holiday(second):
            return dict(INVESTED)
        return dict(FLAT)
