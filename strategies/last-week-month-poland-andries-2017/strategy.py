"""Last-week-of-month effect on Polish equities (EPOL).

Paper: Andries, A. M., Ihnatov, I. and Sprincean, N. (2017), "Do Seasonal
Anomalies Still Exist in Central and Eastern European Countries? A Conditional
Variance Approach", Romanian Journal of Economic Forecasting 20(4), 60-83.

Rules (meta.json "rules"):
1. Decisions are made daily at the close, and orders fill at the next session's
   close.
2. On each session whose calendar day-of-month is 28 or higher, set the target
   weight of EPOL to 1.0 (100% of NAV). This fills at the next session's close,
   which falls on or after day 29 in months with 29 or more days.
3. On every other session, including the first session of a new month, set the
   target weight to 0 (cash, earning nothing). The position is therefore closed
   at the close of the second session of the new month.
4. The result is a position held from about day 29 of each month to the start
   of the next month. The strategy is in the market roughly 15-25% of sessions.
5. No shorting and no leverage. The target weight is only ever 0 or 1.

Implementation notes
* The signal uses only the decision date's calendar day (ctx.date.day); prices
  are not needed beyond the engine's window.
* The target is returned every session. With all of NAV in the single ETF the
  weight stays exactly 1.0 as prices move (and 0.0 when flat), so re-sending the
  same target causes no trades and no costs; only the switches between 0 and 1
  trade.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "EPOL"
ENTRY_DAY = 28
IN_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        in_window = int(ctx.date.day) >= ENTRY_DAY
        return {TICKER: IN_WEIGHT if in_window else 0.0}
