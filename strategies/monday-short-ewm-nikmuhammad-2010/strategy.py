"""Short the Monday effect in Malaysian equities (EWM).

Paper: Nik Muhammad, N. M. and Ab Rahman, N. M. N. (2010), "Efficient Market
Hypothesis and Market Anomaly: Evidence from Day-of-the Week Effect of
Malaysian Exchange", International Journal of Economics and Finance 2(2),
35-42. doi:10.5539/ijef.v2n2p35

Rules (meta.json "rules"):
1. Instrument: EWM only. The portfolio is either 100% short EWM (weight -1.0)
   or flat in cash (weight 0).
2. Decision on each session: set the target weight to -1.0 if the NEXT session
   after the following one (the one whose close-to-close return is earned) is a
   Monday session. Equivalently, on each Thursday, or the second-to-last session
   of the week if the week is shortened by a holiday, set the weight to -1.0.
   The position is filled at the next close (Friday) and earns the Friday-close
   to Monday-close return.
3. On every other session (Friday decision and Monday to Wednesday decisions)
   set the weight to 0, so the short is closed at Monday's close.
4. If Monday is a market holiday, the window covers the Friday close to the
   first session close of the following week.
5. Expect to be invested about 20% of sessions and in cash otherwise. No
   leverage.

Implementation notes
* "Second-to-last session of the week" means: the next session after t is the
  last session of its calendar week. ``ctx`` only says whether t itself ends
  its week, so the next session is found with a small built-in NYSE calendar
  (the schedule is published in advance, so this is not look-ahead).
* The calendar only needs closures that can fall on Tuesday to Friday:
  New Year's Day, Good Friday, Juneteenth (from 2022), Independence Day,
  Thanksgiving, Christmas (with NYSE's weekend observance rules) and the
  special closures of 2018-12-05 and 2025-01-09. Monday holidays never change
  the decision: rule 4 is then handled naturally, because the Friday decision
  returns 0 and that order fills at the first session of the next week.
  Future unscheduled closures cannot be foreseen.
* The weight is restated every session (-1.0 on the decision session, 0.0
  otherwise); restating 0.0 while flat costs nothing.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "EWM"
SHORT_WEIGHT = -1.0
ONE_DAY = pd.Timedelta(days=1)
SPECIAL_CLOSURES = {(2018, 12, 5), (2025, 1, 9)}


def _easter(year: int) -> pd.Timestamp:
    """Gregorian Easter Sunday (anonymous Gregorian algorithm)."""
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


def _same_day(a: pd.Timestamp, b: pd.Timestamp) -> bool:
    return (a.year, a.month, a.day) == (b.year, b.month, b.day)


def _is_closed(day: pd.Timestamp) -> bool:
    """True if NYSE has no session on ``day`` (weekends and Tue-Fri holidays)."""
    if day.day_of_week >= 5:
        return True
    y = day.year
    if (y, day.month, day.day) in SPECIAL_CLOSURES:
        return True
    fixed = [(1, 1), (7, 4), (12, 25)]
    if y >= 2022:
        fixed.append((6, 19))
    for month, dom in fixed:
        holiday = pd.Timestamp(year=y, month=month, day=dom)
        observed = holiday
        if holiday.day_of_week == 5:
            if (month, dom) == (1, 1):
                continue  # NYSE does not close Friday Dec 31 for a Saturday New Year
            observed = holiday - ONE_DAY
        elif holiday.day_of_week == 6:
            observed = holiday + ONE_DAY
        if _same_day(day, observed):
            return True
    if day.month == 11 and day.day_of_week == 3 and 22 <= day.day <= 28:
        return True  # Thanksgiving: fourth Thursday of November
    if _same_day(day, _easter(y) - 2 * ONE_DAY):
        return True  # Good Friday
    return False


def _next_session(day: pd.Timestamp) -> pd.Timestamp:
    nxt = day + ONE_DAY
    while _is_closed(nxt):
        nxt = nxt + ONE_DAY
    return nxt


def _is_last_session_of_week(day: pd.Timestamp) -> bool:
    later = day + ONE_DAY
    while later.day_of_week < 5:
        if not _is_closed(later):
            return False
        later = later + ONE_DAY
    return True


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        today = pd.Timestamp(year=ctx.date.year, month=ctx.date.month, day=ctx.date.day)
        if ctx.is_week_end:
            return {TICKER: 0.0}
        fill_day = _next_session(today)
        if _is_last_session_of_week(fill_day):
            return {TICKER: SHORT_WEIGHT}
        return {TICKER: 0.0}
