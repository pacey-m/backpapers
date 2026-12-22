"""Pre-holiday long in E-mini S&P 500 futures.

Paper: Deepak, R. S. N. and Viswanath, N. S. M. (2012), "Seasonality and
Sensitivity of NSE Nifty - An Econometric Analysis", Manipal University
eprints 146460. https://eprints.manipal.edu/146460/

Rules (meta.json "rules"):
1. Identify NYSE holidays from the session calendar: a holiday is any weekday
   (Monday to Friday) missing between two consecutive NYSE sessions. Exclude
   the weekend itself. A weekday gap that is not a holiday has no effect on
   the rule.
2. For each holiday, let P be the last session before it and Q the first
   session after it. If several consecutive weekdays are missing, treat them
   as one holiday block.
3. Target weight +1.0 in ES=F, held so that the position earns the return from
   the close of P to the close of Q. Given the engine's next-close fill, the
   code must decide on the session before P so the fill lands at P's close,
   and exit with the fill at Q's close.
4. Target weight 0 on all other days (flat, cash earns nothing).
5. Rebalance daily. Expect roughly 9 to 10 holidays a year, so the strategy is
   in the market about 20 to 25 days a year (about 8-10% of the time).

Implementation notes
* ``prices`` only reaches back from the decision date, so the future session
  calendar is rebuilt from the published NYSE holiday rules (New Year's Day,
  Martin Luther King Jr. Day, Washington's Birthday, Good Friday, Memorial Day,
  Juneteenth from 2022, Independence Day, Labor Day, Thanksgiving, Christmas,
  with NYSE's weekend-observance rules; New Year's Day on a Saturday is not
  observed). This is the advance-published schedule, not look-ahead.
* Unscheduled closures in the sample (2018-12-05, George H. W. Bush; 2025-01-09,
  Jimmy Carter) are listed explicitly: both were announced before the decision
  date the rule needs. Future unscheduled closures cannot be anticipated; if one
  happens, the rule simply does not trade it.
* At decision date t, let N1 and N2 be the next two sessions. If a weekday is
  missing between N1 and N2, then N1 is a P, so the target is +1.0 (fills at
  P's close). Otherwise the target is 0. On P itself the next two sessions are
  Q and the one after, so the target becomes 0 and the exit fills at Q's close.
  If Q is itself a P (holidays one session apart), the target stays +1.0 and
  the position is kept, which earns the same close-to-close returns.
* Returns None when the target matches the current holding, so the position is
  not re-traded. If the first decision falls inside a window, the strategy
  begins flat (the target there is 0).
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "ES=F"
LONG_WEIGHT = 1.0
UNSCHEDULED_CLOSURES = (
    (2018, 12, 5),
    (2025, 1, 9),
)
ONE_DAY = pd.Timedelta(days=1)


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> pd.Timestamp:
    first = pd.Timestamp(year, month, 1)
    offset = (weekday - first.day_of_week) % 7
    return pd.Timestamp(year, month, 1 + offset + 7 * (n - 1))


def _last_monday(year: int, month: int, last_day: int) -> pd.Timestamp:
    last = pd.Timestamp(year, month, last_day)
    return last - pd.Timedelta(days=int(last.day_of_week % 7))


def _observed(day: pd.Timestamp) -> pd.Timestamp:
    if day.day_of_week == 5:
        return day - ONE_DAY
    if day.day_of_week == 6:
        return day + ONE_DAY
    return day


def _easter(year: int) -> pd.Timestamp:
    a = year % 19
    b = year // 100
    c = year % 100
    d = b // 4
    e = b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i = c // 4
    k = c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month = (h + l - 7 * m + 114) // 31
    day = ((h + l - 7 * m + 114) % 31) + 1
    return pd.Timestamp(year, month, day)


def _holidays(year: int) -> set[pd.Timestamp]:
    days: set[pd.Timestamp] = set()
    new_year = pd.Timestamp(year, 1, 1)
    if new_year.day_of_week == 6:
        days.add(new_year + ONE_DAY)
    elif new_year.day_of_week < 5:
        days.add(new_year)
    days.add(_nth_weekday(year, 1, 0, 3))           # MLK Day
    days.add(_nth_weekday(year, 2, 0, 3))           # Washington's Birthday
    days.add(_easter(year) - pd.Timedelta(days=2))  # Good Friday
    days.add(_last_monday(year, 5, 31))             # Memorial Day
    if year >= 2022:
        days.add(_observed(pd.Timestamp(year, 6, 19)))  # Juneteenth
    days.add(_observed(pd.Timestamp(year, 7, 4)))   # Independence Day
    days.add(_nth_weekday(year, 9, 0, 1))           # Labor Day
    days.add(_nth_weekday(year, 11, 3, 4))          # Thanksgiving
    days.add(_observed(pd.Timestamp(year, 12, 25))) # Christmas
    for y, m, d in UNSCHEDULED_CLOSURES:
        if y == year:
            days.add(pd.Timestamp(y, m, d))
    return days


def _is_session(day: pd.Timestamp, holidays: set[pd.Timestamp]) -> bool:
    return day.day_of_week < 5 and day not in holidays


def _next_session(day: pd.Timestamp, holidays: set[pd.Timestamp]) -> pd.Timestamp:
    nxt = day + ONE_DAY
    while not _is_session(nxt, holidays):
        nxt = nxt + ONE_DAY
    return nxt


def _weekday_between(start: pd.Timestamp, end: pd.Timestamp) -> bool:
    day = start + ONE_DAY
    while day < end:
        if day.day_of_week < 5:
            return True
        day = day + ONE_DAY
    return False


class Strategy(BaseStrategy):
    universe = ["ES=F"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        today = pd.Timestamp(ctx.date.year, ctx.date.month, ctx.date.day)
        holidays = _holidays(today.year) | _holidays(today.year + 1)
        n1 = _next_session(today, holidays)
        n2 = _next_session(n1, holidays)
        target = LONG_WEIGHT if _weekday_between(n1, n2) else 0.0

        held = float(ctx.holdings.get(TICKER, 0.0))
        if (target > 0.0 and held > 0.0) or (target == 0.0 and held == 0.0):
            return None
        return {TICKER: float(target)}
