"""January seasonality in US stocks.

Paper: Lavin, A. M. (2011), "An Empirical Investigation Of The Persistence Of
Stock And Bond Return Seasonality", Journal of Applied Business Research 16(2).
doi:10.19030/jabr.v16i2.2037

Rules (meta.json "rules"):
1. Trade one instrument, SPY. Check the signal at the close of every NYSE
   session; orders fill at the next session's close.
2. On each decision date, find the second NYSE session after that date using the
   exchange calendar (known in advance, no price data needed): skip weekends and
   the NYSE holidays that fall near the turn of a month in late December,
   January and early February.
3. Those holidays are: Christmas (25 December; the Friday before if it is a
   Saturday, the Monday after if it is a Sunday), New Year's Day (1 January;
   2 January if it is a Sunday; no replacement closure if it is a Saturday, so
   31 December stays a session) and Martin Luther King Jr. Day (third Monday of
   January).
4. If that second session falls in January, set the SPY target weight to 1.0
   (100% of NAV). Otherwise set it to 0.
5. As a result, SPY is bought at the close of the last session of December and
   sold at the close of the last session of January, so the position earns
   exactly the January return.
6. Outside January the portfolio is entirely in cash, which earns nothing. The
   strategy is expected to be out of the market about eleven months in twelve.

Implementation notes
* The signal depends only on the decision date; prices are not used, so no
  warm-up is needed.
* A decision at t fills at the close of t+1 and first earns the return of t+2,
  hence the test on the second session after t.
* Holidays are built for the decision date's year and the following year, so
  late December sees next January's holidays.
* The target (1.0 or 0.0) is returned on every call. Unscheduled closures are
  ignored.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SESSIONS_AHEAD = 2
HOLD_MONTH = 1
SATURDAY = 5
SUNDAY = 6
ONE_DAY = pd.Timedelta(days=1)


def holidays(year: int) -> set[pd.Timestamp]:
    """The NYSE holidays named in rule 3 for one calendar year."""
    closed: set[pd.Timestamp] = set()

    christmas = pd.Timestamp(year=year, month=12, day=25)
    if christmas.day_of_week == SATURDAY:
        closed.add(christmas - ONE_DAY)
    elif christmas.day_of_week == SUNDAY:
        closed.add(christmas + ONE_DAY)
    else:
        closed.add(christmas)

    new_year = pd.Timestamp(year=year, month=1, day=1)
    if new_year.day_of_week == SUNDAY:
        closed.add(new_year + ONE_DAY)
    elif new_year.day_of_week != SATURDAY:
        closed.add(new_year)

    first_monday = new_year + pd.Timedelta(days=(7 - new_year.day_of_week) % 7)
    closed.add(first_monday + pd.Timedelta(days=14))
    return closed


def session_after(date: pd.Timestamp, count: int) -> pd.Timestamp:
    """The ``count``-th NYSE session after ``date``."""
    closed = holidays(date.year) | holidays(date.year + 1)
    day = date.normalize()
    found = 0
    while found < count:
        day = day + ONE_DAY
        if day.day_of_week < SATURDAY and day not in closed:
            found += 1
    return day


class Strategy(BaseStrategy):
    universe = ["SPY"]
    rebalance = "D"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = session_after(ctx.date, SESSIONS_AHEAD)
        return {"SPY": 1.0 if target.month == HOLD_MONTH else 0.0}
