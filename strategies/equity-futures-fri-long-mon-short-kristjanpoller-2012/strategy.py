"""US equity-index futures: Friday-long / weekend-short.

Paper: Kristjanpoller, W. (2012), "Day of the Week Effect in Latin American
Stock Markets", Revista de analisis economico 27(1), 71-89.
doi:10.4067/s0718-88702012000100004

Rules (meta.json "rules"):
1. Universe: ES=F, NQ=F, RTY=F, YM=F. Rebalance daily. Each position uses a
   gross weight of 0.25 per contract, so total gross is at most 1.0.
2. Execution is at the next session's close. Targets are therefore set one
   session ahead of the intended holding window.
3. On a decision date that is a Wednesday, set each of the four weights to
   +0.25. The fill is at Thursday's close, so the long is held through
   Friday's close.
4. On a decision date that is a Thursday, set each of the four weights to
   -0.25. The fill is at Friday's close, so the short is held over the weekend
   to Monday's close.
5. On a decision date that is a Friday, set all weights to 0. The fill at
   Monday's close closes the short.
6. On Mondays and Tuesdays, hold all weights at 0 (flat).
7. Day of week is taken from the decision date's calendar weekday. If the
   Wednesday or Thursday session is a holiday, use the last session before the
   holiday as the corresponding decision day. Otherwise follow the weekday of
   the decision date.

Implementation notes
* The decision date's role is its own weekday, unless the following weekday(s)
  are NYSE holidays: then the session takes the role of the (last) skipped
  Wednesday or Thursday holiday (rule 7). So with a Wednesday holiday the
  Tuesday decision sets the long; with a Thursday holiday (e.g. Thanksgiving)
  the Wednesday decision sets the short, and that week's long leg is skipped
  (Wednesday's own role is replaced; the rules do not move it elsewhere).
* NYSE holidays that can fall on a Wednesday or Thursday are computed from the
  published calendar rules (no look-ahead): New Year's Day, Juneteenth (from
  2022), Independence Day, Christmas, Thanksgiving (4th Thursday of November),
  plus the one-off closures 2018-12-05 and 2025-01-09. Observed-holiday shifts
  only move holidays to Mondays or Fridays, so they do not matter here.
* Explicit target weights are returned every day; an unchanged target trades
  nothing.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

WEIGHT = 0.25
WEDNESDAY = 2
THURSDAY = 3
SPECIAL_CLOSURES = {pd.Timestamp("2018-12-05"), pd.Timestamp("2025-01-09")}


def _is_midweek_holiday(day: pd.Timestamp) -> bool:
    """True if ``day`` (a Wednesday or Thursday) is an NYSE holiday."""
    if day.day_of_week not in (WEDNESDAY, THURSDAY):
        return False
    if day in SPECIAL_CLOSURES:
        return True
    md = (day.month, day.day)
    if md in ((1, 1), (7, 4), (12, 25)):
        return True
    if md == (6, 19) and day.year >= 2022:
        return True
    return day.month == 11 and day.day_of_week == THURSDAY and 22 <= day.day <= 28


class Strategy(BaseStrategy):
    universe = ["ES=F", "NQ=F", "RTY=F", "YM=F"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        date = pd.Timestamp(ctx.date).normalize()
        role = date.day_of_week
        nxt = date + pd.Timedelta(days=1)
        while _is_midweek_holiday(nxt):
            role = nxt.day_of_week
            nxt = nxt + pd.Timedelta(days=1)

        if role == WEDNESDAY:
            w = WEIGHT
        elif role == THURSDAY:
            w = -WEIGHT
        else:
            w = 0.0
        return {t: float(w) for t in self.universe}
