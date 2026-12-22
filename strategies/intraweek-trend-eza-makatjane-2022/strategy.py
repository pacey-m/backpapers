"""Intra-week trend rule on South Africa (EZA).

Paper: Makatjane, K. D. and Moroke, N. D. (2022), "Examining stylized facts and
trends of FTSE/JSE TOP40: a parametric and Non-Parametric approach", Data
Science in Finance and Economics. doi:10.3934/dsfe.2022015

Rules (meta.json "rules"):
1. Universe: EZA only. Rebalance daily; the weekday is read from the decision
   date's calendar day.
2. On each Tuesday close (or the last session before Wednesday if Tuesday is a
   holiday), compute the return from the previous week's last session close to
   this close.
3. If that return is greater than 0, set the target weight to +1.0 EZA;
   otherwise set it to 0 (cash). The order fills at the next session's close,
   normally Wednesday.
4. On each Thursday close, set the target weight to 0. The order fills at
   Friday's close, so the position earns the Thursday and Friday returns.
5. On all other days, return no change.
6. The strategy is expected to be out of the market about 60% of the time or
   more: always from Friday close to Wednesday close, and also in the late week
   after a down early week.

Implementation notes
* Weekday = ctx.date.day_of_week (Monday = 0). The "previous week's last session
  close" is the last row of ``prices`` dated before the Monday of t's calendar
  week. If the window has no such row, or the return is NaN, return no change.
* "Tuesday is a holiday": a Monday decision is the signal day when the next day
  (Tuesday) is a scheduled NYSE full-day holiday. Tuesdays can only be fixed-date
  holidays (Jan 1, Jun 19 from 2022, Jul 4, Dec 25), which are never shifted to
  another day, so they are checked by date.
* Thursday holiday (Thanksgiving = 4th Thursday of November, or Jan 1 / Jun 19 /
  Jul 4 / Dec 25 on a Thursday): the exit order is sent at the Wednesday close
  instead, so it still fills at Friday's close and the position is not held over
  the weekend (as the extraction notes require).
* Safety net, not in the rules: if a position is somehow still held at a Friday
  decision (an unscheduled Thursday closure), it is closed then.
  Unscheduled closures (e.g. national days of mourning) are not anticipated.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "EZA"
LONG_WEIGHT = 1.0
THRESHOLD = 0.0


def _fixed_holiday(day: pd.Timestamp) -> bool:
    """Scheduled NYSE fixed-date holiday falling on a weekday (Tue/Thu only used)."""
    md = (day.month, day.day)
    if md in ((1, 1), (7, 4), (12, 25)):
        return True
    return md == (6, 19) and day.year >= 2022


def _thanksgiving(day: pd.Timestamp) -> bool:
    return day.month == 11 and day.day_of_week == 3 and 22 <= day.day <= 28


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 15

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        t = ctx.date.normalize()
        wd = t.day_of_week
        nxt = t + pd.Timedelta(days=1)

        signal_day = wd == 1 or (wd == 0 and _fixed_holiday(nxt))
        exit_day = wd == 3 or (wd == 2 and (_fixed_holiday(nxt) or _thanksgiving(nxt)))

        if signal_day:
            week_start = t - pd.Timedelta(days=int(wd))
            prev = prices[TICKER].loc[prices.index < week_start].dropna()
            if prev.empty:
                return None
            ref = float(prev.iloc[-1])
            close = float(prices[TICKER].iloc[-1])
            if not (ref > 0.0) or close != close:
                return None
            ret = close / ref - 1.0
            return {TICKER: LONG_WEIGHT if ret > THRESHOLD else 0.0}

        if exit_day:
            return {TICKER: 0.0}

        if wd == 4 and ctx.holdings.get(TICKER, 0.0) != 0.0:
            return {TICKER: 0.0}

        return None
