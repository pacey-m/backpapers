"""Short SPY over the daylight saving time change weekend.

Paper: Gerlach, J. R. (2010), "Daylight and Investor Sentiment: A Second Look
at Two Stock Market Behavioral Anomalies", The Journal of Financial Research.
doi:10.1111/j.1475-6803.2010.01275.x

Rules (meta.json "rules"):
1. Universe: SPY only. Rebalance daily (D). The target weight is 0 except as
   stated below.
2. DST change dates (US rules): the second Sunday of March and the first Sunday
   of November of each year.
3. On the decision date that is the Thursday before each DST Sunday (the
   session before the Friday), set the target weight of SPY to -1.0. The trade
   fills at Friday's close.
4. (Superseded by rule 6.)
5. (Superseded by rule 6: draft about covering at Tuesday's close.)
6. Resolved choice: hold the short from the Friday close to the Monday close.
   The weight is -1.0 on the Thursday decision date and 0 on the Friday
   decision date, so the trade fills Friday close in and Monday close out.
7. All other days: weight 0 (cash).

Implementation notes
* DST Sundays are computed from the calendar for the decision date's year.
* The Thursday decision date is the session falling exactly three calendar days
  before a DST Sunday. With US rules the Thursday and Friday before the second
  Sunday of March (Mar 5-13) and the first Sunday of November (Oct 29-Nov 5)
  are never NYSE holidays, so the "last session before the weekend" fallback in
  the extraction notes is not needed in practice. As a guard, if the Thursday
  is itself the last session of its week (Friday closed), it is not used as an
  entry, because the fill would then land after the weekend.
* Entry: return {"SPY": -1.0} on the Thursday decision date. Exit: on any later
  decision date with a SPY position held (normally the Friday, right after the
  entry filled at Friday's close) return {"SPY": 0.0}, so the short covers at
  Monday's close. Otherwise return None (stay flat, no trade).
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SHORT_WEIGHT = -1.0
DAYS_THURSDAY_TO_SUNDAY = 3


def _nth_sunday(year: int, month: int, n: int) -> pd.Timestamp:
    first = pd.Timestamp(year=year, month=month, day=1)
    offset = (6 - first.day_of_week) % 7  # Monday = 0, Sunday = 6
    return first + pd.Timedelta(days=offset + 7 * (n - 1))


def _dst_sundays(year: int) -> list[pd.Timestamp]:
    return [_nth_sunday(year, 3, 2), _nth_sunday(year, 11, 1)]


class Strategy(BaseStrategy):
    universe = ["SPY"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        t = pd.Timestamp(ctx.date).normalize()
        is_entry_day = (
            t.day_of_week == 3
            and not ctx.is_week_end
            and (t + pd.Timedelta(days=DAYS_THURSDAY_TO_SUNDAY)) in _dst_sundays(t.year)
        )
        if is_entry_day:
            return {"SPY": SHORT_WEIGHT}
        if ctx.holdings.get("SPY", 0.0) != 0.0:
            return {"SPY": 0.0}
        return None
