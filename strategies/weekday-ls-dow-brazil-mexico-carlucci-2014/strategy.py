"""Weekday effect: long Friday / short Monday on DIA, EWZ and EWW.

Paper: Carlucci, F. V., Pimenta Junior, T., Lima, F. G. and Gaio, L. E. (2014),
"The 'Week-Day Effect' Anomaly in the Behavior of Stock Index Returns of
Brazil, Mexico and the U.S.A.", Business and Management Review 3(9).

Rules (meta.json "rules"):
1. Universe: DIA, EWZ, EWW, equal weight, each 1/3 of the basket.
2. Rebalance daily. Target the holding pattern below, remembering that a
   decision at a close fills at the next session's close.
3. Friday leg: hold the basket long (+1/3 each) from Thursday close to Friday
   close. Set the long target at Wednesday's close (fills at Thursday's close);
   if Wednesday or Thursday is a holiday, use the session before the Friday
   session as the fill date and the session before that as the decision date.
4. Monday leg: hold the basket short (-1/3 each) from Friday close to the next
   session's close (the following Monday, or the next session after a
   holiday). Set the short target at Thursday's close (fills at Friday's close).
5. After the Monday leg ends, go flat. Set weights to 0 at Friday's close
   (fills at Monday's close), and stay at 0 through Tuesday and Wednesday
   decisions until the next Wednesday close sets the long.
6. Concretely, by decision day: Wednesday close -> +1/3 each; Thursday close
   -> -1/3 each; Friday close -> 0; Monday, Tuesday close -> 0 (no position).
7. Gross exposure is at most 1. Idle capital stays in cash earning nothing.

Implementation notes
* "Friday session" is read as the week's final session F (Friday, or Thursday
  in a Good Friday week). The decision two sessions before F sets the long,
  the decision one session before F sets the short, and every other decision
  (including F itself, ctx.is_week_end) sets 0. In a normal week this is
  exactly Wed -> long, Thu -> short, otherwise flat.
* To know how many sessions remain in the week after the decision date, the
  strategy computes the regular NYSE holiday calendar (published in advance,
  so not look-ahead) plus the two past unscheduled closures (2018-12-05,
  2025-01-09). A future unscheduled closure would not be anticipated.
  ctx.is_week_end is used as the authoritative marker of the final session.
* Positions are close-to-close, so the Monday leg runs to the next session's
  close automatically (Tuesday after a Monday holiday).
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKERS = ["DIA", "EWZ", "EWW"]
LEG = 1.0 / 3.0
SPECIAL_CLOSURES = {pd.Timestamp("2018-12-05"), pd.Timestamp("2025-01-09")}


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> pd.Timestamp:
    first = pd.Timestamp(year=year, month=month, day=1)
    offset = (weekday - first.day_of_week) % 7
    return first + pd.Timedelta(days=offset + 7 * (n - 1))


def _last_weekday(year: int, month: int, weekday: int) -> pd.Timestamp:
    last = pd.Timestamp(year=year, month=month, day=1) + pd.offsets.MonthEnd(0)
    return last - pd.Timedelta(days=(last.day_of_week - weekday) % 7)


def _observed(day: pd.Timestamp) -> pd.Timestamp:
    if day.day_of_week == 5:
        return day - pd.Timedelta(days=1)
    if day.day_of_week == 6:
        return day + pd.Timedelta(days=1)
    return day


def _easter(year: int) -> pd.Timestamp:
    a = year % 19
    b, c = divmod(year, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month = (h + l - 7 * m + 114) // 31
    day = (h + l - 7 * m + 114) % 31 + 1
    return pd.Timestamp(year=year, month=month, day=day)


def _nyse_holidays(year: int) -> set[pd.Timestamp]:
    days = set()
    new_year = pd.Timestamp(year=year, month=1, day=1)
    if new_year.day_of_week != 5:  # a Saturday New Year is not observed
        days.add(_observed(new_year))
    days.add(_nth_weekday(year, 1, 0, 3))   # Martin Luther King Jr. Day
    days.add(_nth_weekday(year, 2, 0, 3))   # Presidents' Day
    days.add(_easter(year) - pd.Timedelta(days=2))  # Good Friday
    days.add(_last_weekday(year, 5, 0))     # Memorial Day
    if year >= 2022:
        days.add(_observed(pd.Timestamp(year=year, month=6, day=19)))
    days.add(_observed(pd.Timestamp(year=year, month=7, day=4)))
    days.add(_nth_weekday(year, 9, 0, 1))   # Labor Day
    days.add(_nth_weekday(year, 11, 3, 4))  # Thanksgiving
    days.add(_observed(pd.Timestamp(year=year, month=12, day=25)))
    return days


def _sessions_left_in_week(day: pd.Timestamp) -> int:
    holidays = _nyse_holidays(day.year) | _nyse_holidays(day.year + 1) | SPECIAL_CLOSURES
    count = 0
    for k in range(1, 5 - day.day_of_week):
        nxt = day + pd.Timedelta(days=k)
        if nxt not in holidays:
            count += 1
    return count


class Strategy(BaseStrategy):
    universe = TICKERS
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in TICKERS}
        if ctx.is_week_end:
            return flat
        day = pd.Timestamp(ctx.date)
        if day.tzinfo is not None:
            day = day.tz_localize(None)
        day = day.normalize()
        left = _sessions_left_in_week(day)
        if left == 2:
            return {t: LEG for t in TICKERS}
        if left == 1:
            return {t: -LEG for t in TICKERS}
        return flat
