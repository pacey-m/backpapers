"""Tuesday effect in emerging-market equities (long EEM over Tuesday only).

Paper: Hussain, F., Ali, M. J., Hamid, K., Shahid, R., Akash, I. and Khan, M. I.
(2011), "Day of the Week Effect and Stock Returns: (Evidence from Karachi Stock
Exchange-Pakistan)", The Far East Journal of Psychology and Business 3(3), 25-31.

Rules (meta.json "rules"):
1. Instrument: EEM. Cash earns nothing.
2. Goal: earn EEM's Tuesday close-to-close return (Monday close to Tuesday close).
3. Because trades fill at the next session's close, the strategy decides on the
   session before the Monday close.
4. On the last session of each week, normally Friday, set the EEM target weight
   to +1.0. It fills at Monday's close and earns Tuesday's return.
5. On every other session, including Mondays, set the target weight to 0.
   Monday's flat decision fills at Tuesday's close, so the position is closed at
   the end of Tuesday.
6. Weeks whose Monday is an NYSE holiday: the Tuesday is then the first session
   of the week. Decide on the session before that Tuesday's previous close, so
   that the position is bought at the close before Tuesday and sold at the
   Tuesday close.
7. If Tuesday is itself a holiday, skip that week.
8. The strategy is in the market about 20% of the time and flat otherwise.

Implementation notes
* All rules reduce to one test: on decision date d, find the next NYSE session n
  and the session after it, m. If m is a Tuesday, target +1.0 (fills at n's
  close, the close before Tuesday, and earns Tuesday's return); otherwise 0.0.
  Normal week: Friday -> Monday -> Tuesday. Monday holiday: Thursday -> Friday ->
  Tuesday (rule 6, read as "decide two sessions before the Tuesday"). Tuesday
  holiday: no session two ahead is a Tuesday, so the week is skipped (rule 7).
  The 0.0 decided on the following session fills at Tuesday's close (rule 5).
* ``prices`` ends at d, so future sessions come from the NYSE holiday rules,
  coded here (the schedule is published in advance, so this is not
  look-ahead). Known special closures in the backtest window are listed;
  closures announced after the fact (none so far affecting a Tuesday setup)
  cannot be foreseen.
* Re-sending 0.0 while flat trades nothing, so it costs nothing.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "EEM"
LONG_WEIGHT = 1.0
TUESDAY = 1  # pandas day_of_week: Monday = 0

# Unscheduled full-day NYSE closures (announced days in advance).
SPECIAL_CLOSURES = {
    pd.Timestamp("2018-12-05"),  # President G. H. W. Bush national day of mourning
    pd.Timestamp("2025-01-09"),  # President Carter national day of mourning
}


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
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month = (h + l - 7 * m + 114) // 31
    day = ((h + l - 7 * m + 114) % 31) + 1
    return pd.Timestamp(year, month, day)


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> pd.Timestamp:
    first = pd.Timestamp(year, month, 1)
    offset = (weekday - first.day_of_week) % 7
    return first + pd.Timedelta(days=offset + 7 * (n - 1))


def _last_weekday(year: int, month: int, weekday: int) -> pd.Timestamp:
    last = pd.Timestamp(year, month, 1) + pd.offsets.MonthEnd(0)
    back = (last.day_of_week - weekday) % 7
    return last - pd.Timedelta(days=back)


def _observed(date: pd.Timestamp) -> pd.Timestamp:
    """Saturday holidays move to Friday, Sunday holidays to Monday."""
    if date.day_of_week == 5:
        return date - pd.Timedelta(days=1)
    if date.day_of_week == 6:
        return date + pd.Timedelta(days=1)
    return date


def _nyse_holidays(year: int) -> set[pd.Timestamp]:
    hol = set()
    new_year = pd.Timestamp(year, 1, 1)
    if new_year.day_of_week == 6:
        hol.add(new_year + pd.Timedelta(days=1))
    elif new_year.day_of_week != 5:  # NYSE does not observe a Saturday New Year
        hol.add(new_year)
    hol.add(_nth_weekday(year, 1, 0, 3))   # Martin Luther King Jr. Day
    hol.add(_nth_weekday(year, 2, 0, 3))   # Washington's Birthday
    hol.add(_easter(year) - pd.Timedelta(days=2))  # Good Friday
    hol.add(_last_weekday(year, 5, 0))     # Memorial Day
    if year >= 2022:
        hol.add(_observed(pd.Timestamp(year, 6, 19)))  # Juneteenth
    hol.add(_observed(pd.Timestamp(year, 7, 4)))       # Independence Day
    hol.add(_nth_weekday(year, 9, 0, 1))   # Labor Day
    hol.add(_nth_weekday(year, 11, 3, 4))  # Thanksgiving
    hol.add(_observed(pd.Timestamp(year, 12, 25)))     # Christmas
    return hol


def _is_session(date: pd.Timestamp, holidays: set[pd.Timestamp]) -> bool:
    return date.day_of_week < 5 and date not in holidays and date not in SPECIAL_CLOSURES


def _sessions_after(date: pd.Timestamp, count: int) -> list[pd.Timestamp]:
    holidays = _nyse_holidays(date.year) | _nyse_holidays(date.year + 1)
    out = []
    day = date
    while len(out) < count:
        day = day + pd.Timedelta(days=1)
        if _is_session(day, holidays):
            out.append(day)
    return out


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        today = pd.Timestamp(ctx.date)
        if today.tzinfo is not None:
            today = today.tz_localize(None)
        today = today.normalize()
        _, after_next = _sessions_after(today, 2)
        weight = LONG_WEIGHT if after_next.day_of_week == TUESDAY else 0.0
        return {TICKER: float(weight)}
