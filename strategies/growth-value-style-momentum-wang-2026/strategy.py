"""Monthly growth-value style momentum rotation (Strong rule).

Paper: Wang, Z.J., Zhang, W. and Pinsky, E. (2026), "Momentum-Driven
Growth-Value Style Rotation Across Multiple Rebalancing Frequencies: Evidence
from the U.S. and Chinese Equity Markets", Investment 1(1).
doi:10.3390/investment1010003

Rules (meta.json "rules"):
1. Universe: IVW (growth) and IVE (value).
2. On the last session of each month, compute each ETF's return over the month
   just ended: its adjusted close on this month-end session divided by its
   adjusted close on the previous month's last session, minus 1.
3. Set a 100% weight on the ETF with the higher past-month return (the winning
   style) and 0% on the other.
4. If the two returns are exactly equal, keep the current holdings. If there
   are no holdings yet, hold 50% in each ETF.
5. The portfolio is always fully invested, long-only, with no cash and no
   leverage. Trades execute at the next session's close, as the engine does.

Implementation notes
* Month-end closes are the last close of each calendar month in the window.
  The decision date's close is the latest row, so it is the "current
  month-end close"; the previous calendar month's last close is the base.
  (The engine's one forced initial decision, two sessions before OOS_START, is
  not a month-end; there the latest close stands in for it.)
* If the window lacks a previous month-end close (or a return is not finite),
  hold 50% in each ETF.
* "Keep the current holdings" on an exact tie is implemented by returning
  None (no trade, positions keep drifting).
* lookback = 60 sessions always contains the previous month's last session.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

GROWTH = "IVW"
VALUE = "IVE"
HALF = 0.5


class Strategy(BaseStrategy):
    universe = [GROWTH, VALUE]
    rebalance = "M"
    lookback = 60

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        if len(month_end) < 2:
            return {GROWTH: HALF, VALUE: HALF}

        current = month_end.iloc[-1]
        previous = month_end.iloc[-2]
        r_growth = float(current[GROWTH] / previous[GROWTH] - 1.0)
        r_value = float(current[VALUE] / previous[VALUE] - 1.0)
        if not (math.isfinite(r_growth) and math.isfinite(r_value)):
            return {GROWTH: HALF, VALUE: HALF}

        if r_growth > r_value:
            return {GROWTH: 1.0, VALUE: 0.0}
        if r_value > r_growth:
            return {GROWTH: 0.0, VALUE: 1.0}

        # Exact tie: keep current holdings, or start 50/50 if none.
        if ctx.holdings:
            return None
        return {GROWTH: HALF, VALUE: HALF}
