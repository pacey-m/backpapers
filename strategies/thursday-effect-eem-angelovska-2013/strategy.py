"""Thursday day-of-the-week effect (emerging-market proxy).

Paper: Angelovska, J. (2013), "An Econometric Analysis of Market Anomaly - Day
of the Week Effect on a Small Emerging Market", International Journal of
Academic Research in Accounting, Finance and Management Sciences 3(1), 314-322.

Rules (meta.json "rules"):
1. Universe: EEM only. Rebalance daily (D).
2. Fills happen at the next session's close, so to earn the Thursday
   close-to-close return (Wednesday close to Thursday close), set the target
   weight on Tuesday's decision date to +1.0 EEM. The fill is then Wednesday's
   close.
3. On Wednesday's decision date, set the target weight to 0. The fill is
   Thursday's close, which exits the position.
4. On all other decision dates (Mon, Thu, Fri) the target is 0 (cash). If
   Tuesday or Wednesday is a market holiday, use the last session before the
   Wednesday-close-to-Thursday-close window as the entry decision and the
   Wednesday session as the exit. If Thursday is a holiday, skip that week.
5. Cash earns nothing. The strategy is out of the market about 80% of the time.

Implementation notes
* The rule is "hold EEM for exactly the session that ends at Thursday's close".
  On each decision date t the next two NYSE sessions n1, n2 are computed:
  if n2 is a Thursday, target +1.0 (fill at n1's close, normally Wednesday);
  otherwise target 0 (if n1 is a Thursday, this is the exit, filled at
  Thursday's close). With no holidays this is exactly "Tuesday -> +1.0,
  every other day -> 0".
* Holiday reading (simplest): if Tuesday is a holiday, Monday is the entry
  decision. If Wednesday is a holiday, the position is held over the session
  that ends at Thursday's close (Tuesday close to Thursday close), with entry
  decided on Monday and exit decided on Tuesday. If Thursday is a holiday, no
  session is a Thursday and nothing is bought that week.
* The engine does not pass future session dates, so the NYSE calendar is
  rebuilt from the published holiday rules (New Year, MLK, Presidents, Good
  Friday, Memorial, Juneteenth from 2022, Independence, Labor, Thanksgiving,
  Christmas, with the NYSE weekend-observance rules) plus the known special
  closures (2018-12-05, 2025-01-09). An unscheduled closure that was not
  announced in advance cannot be anticipated.
* Returning 0.0 while already flat trades nothing, so no cost is charged.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "EEM"
WEIGHT = 1.0
THURSDAY = 3
SPECIAL_CLOSURES = ("2018-12-05", "2025-01-09")


def _observed(d: pd.Timestamp) -> pd.Timestamp:
    if d.day_of_week == 5:
        return d - pd.Timedelta(days=1)
    if d.day_of_week == 6:
        return d + pd.Timedelta(days=1)
    return d


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> pd.Timestamp:
    first = pd.Timestamp(year, month, 1)
    offset = (weekday - first.day_of_week) % 7
    return first + pd.Timedelta(days=offset + 7 * (n - 1))


def _easter(year: int) -> pd.Timestamp:
    a = year % 19
    b, c = divmod(year, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    ell = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * ell) // 451
    month = (h + ell - 7 * m + 114) // 31
    day = (h + ell - 7 * m + 114) % 31 + 1
    return pd.Timestamp(year, month, day)


def _nyse_holidays(year: int) -> set[pd.Timestamp]:
    hols: set[pd.Timestamp] = set()
    new_year = pd.Timestamp(year, 1, 1)
    if new_year.day_of_week != 5:  # Saturday New Year is not observed on Friday
        hols.add(_observed(new_year))
    hols.add(_nth_weekday(year, 1, 0, 3))   # Martin Luther King Jr. Day
    hols.add(_nth_weekday(year, 2, 0, 3))   # Presidents' Day
    hols.add(_easter(year) - pd.Timedelta(days=2))  # Good Friday
    last_may = pd.Timestamp(year, 5, 31)
    hols.add(last_may - pd.Timedelta(days=last_may.day_of_week % 7))  # Memorial Day
    if year >= 2022:
        hols.add(_observed(pd.Timestamp(year, 6, 19)))  # Juneteenth
    hols.add(_observed(pd.Timestamp(year, 7, 4)))       # Independence Day
    hols.add(_nth_weekday(year, 9, 0, 1))   # Labor Day
    hols.add(_nth_weekday(year, 11, 3, 4))  # Thanksgiving
    hols.add(_observed(pd.Timestamp(year, 12, 25)))     # Christmas
    for s in SPECIAL_CLOSURES:
        d = pd.Timestamp(s)
        if d.year == year:
            hols.add(d)
    return hols


def _next_session(d: pd.Timestamp, hols: set[pd.Timestamp]) -> pd.Timestamp:
    nxt = d + pd.Timedelta(days=1)
    while nxt.day_of_week >= 5 or nxt in hols:
        nxt = nxt + pd.Timedelta(days=1)
    return nxt


class Strategy(BaseStrategy):
    universe = ["EEM"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        t = pd.Timestamp(ctx.date.year, ctx.date.month, ctx.date.day)
        hols = _nyse_holidays(t.year) | _nyse_holidays(t.year + 1)
        n1 = _next_session(t, hols)
        n2 = _next_session(n1, hols)
        if n2.day_of_week == THURSDAY:
            return {TICKER: WEIGHT}
        return {TICKER: 0.0}
