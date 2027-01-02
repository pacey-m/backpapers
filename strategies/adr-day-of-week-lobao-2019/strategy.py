"""Day-of-the-week effect in ADRs.

Paper: Lobão, J. (2019), "Seasonal anomalies in the market for American
depository receipts", Journal of Economics, Finance and Administrative Science
24(48), 241-265. doi:10.1108/jefas-09-2018-0088

The paper only regresses daily returns on weekday dummies; the trading rule
below is ours.

Rules (meta.json "rules"):
1. Two legs, each with a fixed 50% of NAV (our choice): EEM stands for the
   emerging-market ADR index and EFA for the developed-market ADR index. A leg
   that is not held stays in cash.
2. The emerging-market leg holds 50% EEM over the Wednesday, Thursday and Friday
   sessions, meaning the close-to-close returns ending on those days. It is out
   on about 40% of sessions.
3. The developed-market leg holds 50% EFA over the Thursday session only, from
   Wednesday's close to Thursday's close. It is out on about 80% of sessions.
4. Over Monday and Tuesday sessions both weights are zero. There are no short
   positions, filters, stops or volatility scaling.
5. Timing: rebalance daily. Orders fill at the next session's close, so on each
   decision date t find the second NYSE session after t (call it s) from the
   exchange's holiday calendar. The target is EEM 50% if s is a Wednesday,
   Thursday or Friday (otherwise 0), and EFA 50% if s is a Thursday (otherwise
   0). The weekday is that of the actual session s, and a holiday is not shifted
   to another day.

Implementation notes
* The full target is returned on every decision date, so a held leg is brought
  back to exactly 50% of NAV each day.
* The sessions after t are not in the price data, so the NYSE holiday calendar
  is built here: New Year's Day (Sunday moves to Monday, Saturday is not
  observed), Martin Luther King Day, Presidents' Day, Good Friday, Memorial Day,
  Juneteenth (from 2022), Independence Day, Labor Day, Thanksgiving, Christmas,
  and the one-off closures of 2018-12-05 and 2025-01-09.
* Half-day sessions count as normal sessions.
* No price history is needed, so lookback = 1.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LEG_WEIGHT = 0.50
# pandas day_of_week: Monday = 0 ... Sunday = 6
EEM_DAYS = (2, 3, 4)  # Wednesday, Thursday, Friday
EFA_DAYS = (3,)       # Thursday
SESSIONS_AHEAD = 2
JUNETEENTH_FIRST_YEAR = 2022
ONE_OFF_CLOSURES = (pd.Timestamp("2018-12-05"), pd.Timestamp("2025-01-09"))
ONE_DAY = pd.Timedelta(days=1)


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> pd.Timestamp:
    """The n-th given weekday of a month."""
    first = pd.Timestamp(year=year, month=month, day=1)
    offset = (weekday - first.day_of_week) % 7 + 7 * (n - 1)
    return first + pd.Timedelta(days=offset)


def _observed(day: pd.Timestamp) -> pd.Timestamp:
    """A Saturday holiday moves to Friday, a Sunday one to Monday."""
    if day.day_of_week == 5:
        return day - ONE_DAY
    if day.day_of_week == 6:
        return day + ONE_DAY
    return day


def _easter(year: int) -> pd.Timestamp:
    """Easter Sunday (anonymous Gregorian computus)."""
    a = year % 19
    b, c = divmod(year, 100)
    d, e = divmod(b, 4)
    g = (b - (b + 8) // 25 + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month, day = divmod(h + l - 7 * m + 114, 31)
    return pd.Timestamp(year=year, month=month, day=day + 1)


def _holidays(year: int) -> list[pd.Timestamp]:
    """Scheduled NYSE holidays of one year."""
    new_year = pd.Timestamp(year=year, month=1, day=1)
    if new_year.day_of_week == 6:
        new_year = new_year + ONE_DAY
    may_end = pd.Timestamp(year=year, month=5, day=31)
    holidays = [
        new_year,
        _nth_weekday(year, 1, 0, 3),                          # Martin Luther King Day
        _nth_weekday(year, 2, 0, 3),                          # Presidents' Day
        _easter(year) - pd.Timedelta(days=2),                 # Good Friday
        may_end - pd.Timedelta(days=may_end.day_of_week),     # Memorial Day
        _observed(pd.Timestamp(year=year, month=7, day=4)),   # Independence Day
        _nth_weekday(year, 9, 0, 1),                          # Labor Day
        _nth_weekday(year, 11, 3, 4),                         # Thanksgiving
        _observed(pd.Timestamp(year=year, month=12, day=25)),  # Christmas
    ]
    if year >= JUNETEENTH_FIRST_YEAR:
        holidays.append(_observed(pd.Timestamp(year=year, month=6, day=19)))
    return holidays


def _is_session(day: pd.Timestamp) -> bool:
    return day.day_of_week < 5 and day not in ONE_OFF_CLOSURES and day not in _holidays(day.year)


def _session_after(date: pd.Timestamp, count: int) -> pd.Timestamp:
    """The count-th NYSE session after ``date``."""
    day = date.normalize()
    found = 0
    while found < count:
        day = day + ONE_DAY
        if _is_session(day):
            found += 1
    return day


class Strategy(BaseStrategy):
    universe = ["EEM", "EFA"]
    rebalance = "D"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        weekday = _session_after(ctx.date, SESSIONS_AHEAD).day_of_week
        return {
            "EEM": LEG_WEIGHT if weekday in EEM_DAYS else 0.0,
            "EFA": LEG_WEIGHT if weekday in EFA_DAYS else 0.0,
        }
