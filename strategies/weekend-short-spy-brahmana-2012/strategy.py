"""Weekend effect: short SPY over the weekend.

Paper: Brahmana, R. K., Hooy, C.-W. and Ahmad, Z. (2012), "Psychological
factors on irrational financial decision making: Case of day-of-the week
anomaly", International Journal of Ethics and Systems.
doi:10.1108/08288661211277317

Rules (meta.json "rules"):
1. Run daily on NYSE sessions. The engine fills a decision at the next
   session's close, so the weight set on day t is the position held from
   close t+1 to close t+2.
2. On each Thursday session (or the last session before a Friday if Friday is
   a holiday), set the SPY target weight to -1.0. It fills at the Friday close.
3. On each Friday session (or the last session of the week), set the SPY
   target weight to 0. It fills at the Monday close, so the short covers
   exactly the Friday-close to Monday-close return.
4. On all other days, set the weight to 0.
5. The strategy is in the market only on weekends, roughly 20% of sessions.
   There is no leverage and cash earns nothing.

Implementation notes
* Reading of rule 2 (with the extraction notes): the short is set on the
  second-to-last session of the week, i.e. on day t when the next session
  t+1 is the last session of t's week. It then fills at the close of the
  week's last session (normally Friday; Thursday when Friday is a holiday,
  in which case the short is set on Wednesday) and is covered by the 0
  set on the week's last session, filling at the close of the next week's
  first session. In a normal week this is exactly "short on Thursday".
* The engine does not pass the session calendar, so the upcoming sessions
  are derived from the published NYSE holiday rules (New Year's Day, MLK
  Day, Presidents' Day, Good Friday, Memorial Day, Juneteenth from 2022,
  Independence Day, Labor Day, Thanksgiving, Christmas, with the NYSE
  weekend-observance rules) plus the announced special closures in the
  backtest period. The calendar is published in advance, so this is not
  look-ahead. An unscheduled future closure would not be anticipated.
* Weeks are Monday-to-Sunday calendar weeks.
* Every day returns an explicit target (-1.0 or 0.0); re-sending 0.0 while
  flat trades nothing.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SHORT_WEIGHT = -1.0
ONE_DAY = pd.Timedelta(days=1)

# Announced one-off NYSE closures on weekdays within the backtest period.
SPECIAL_CLOSURES = frozenset(
    {
        pd.Timestamp("2018-12-05"),  # national day of mourning, G. H. W. Bush
        pd.Timestamp("2025-01-09"),  # national day of mourning, J. Carter
    }
)


def _easter(year: int) -> pd.Timestamp:
    """Gregorian Easter Sunday (anonymous Gregorian algorithm)."""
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
    lv = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * lv) // 451
    month = (h + lv - 7 * m + 114) // 31
    day = ((h + lv - 7 * m + 114) % 31) + 1
    return pd.Timestamp(year=year, month=month, day=day)


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> pd.Timestamp:
    first = pd.Timestamp(year=year, month=month, day=1)
    offset = (weekday - first.day_of_week) % 7 + 7 * (n - 1)
    return first + pd.Timedelta(days=offset)


def _last_weekday(year: int, month: int, weekday: int) -> pd.Timestamp:
    last = pd.Timestamp(year=year, month=month, day=1) + pd.offsets.MonthEnd(0)
    return last - pd.Timedelta(days=(last.day_of_week - weekday) % 7)


def _observed(day: pd.Timestamp) -> pd.Timestamp:
    """Saturday holidays move to Friday, Sunday holidays to Monday."""
    if day.day_of_week == 5:
        return day - ONE_DAY
    if day.day_of_week == 6:
        return day + ONE_DAY
    return day


def _holidays(year: int) -> set[pd.Timestamp]:
    out: set[pd.Timestamp] = set()
    new_year = pd.Timestamp(year=year, month=1, day=1)
    if new_year.day_of_week == 6:
        out.add(new_year + ONE_DAY)  # Saturday New Year's Day is not observed
    elif new_year.day_of_week < 5:
        out.add(new_year)
    out.add(_nth_weekday(year, 1, 0, 3))  # Martin Luther King Jr. Day
    out.add(_nth_weekday(year, 2, 0, 3))  # Presidents' Day
    out.add(_easter(year) - pd.Timedelta(days=2))  # Good Friday
    out.add(_last_weekday(year, 5, 0))  # Memorial Day
    if year >= 2022:
        out.add(_observed(pd.Timestamp(year=year, month=6, day=19)))  # Juneteenth
    out.add(_observed(pd.Timestamp(year=year, month=7, day=4)))  # Independence Day
    out.add(_nth_weekday(year, 9, 0, 1))  # Labor Day
    out.add(_nth_weekday(year, 11, 3, 4))  # Thanksgiving
    out.add(_observed(pd.Timestamp(year=year, month=12, day=25)))  # Christmas
    return out


def _is_session(day: pd.Timestamp) -> bool:
    if day.day_of_week >= 5:
        return False
    if day in SPECIAL_CLOSURES:
        return False
    return day not in _holidays(day.year)


def _next_session(day: pd.Timestamp) -> pd.Timestamp:
    nxt = day + ONE_DAY
    while not _is_session(nxt):
        nxt = nxt + ONE_DAY
    return nxt


def _week_start(day: pd.Timestamp) -> pd.Timestamp:
    return day - pd.Timedelta(days=day.day_of_week)


class Strategy(BaseStrategy):
    universe = ["SPY"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        today = pd.Timestamp(ctx.date).normalize()
        next1 = _next_session(today)
        next2 = _next_session(next1)
        # t is the second-to-last session of its week: the next session is in
        # the same week and is that week's last session.
        second_to_last = (
            _week_start(next1) == _week_start(today)
            and _week_start(next2) != _week_start(next1)
        )
        return {"SPY": SHORT_WEIGHT if second_to_last else 0.0}
