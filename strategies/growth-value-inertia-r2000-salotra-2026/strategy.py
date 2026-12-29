"""Monthly growth-value inertia on the Russell 2000 style ETFs (IWO, IWN).

Paper: Salotra, G. and Pinsky, E. (2026), "Inertia or Reversal? Cost-Aware
Optimization of Growth-Value Rotation with Exchange-Traded Funds", Risks 14,
262. doi:10.3390/risks14110262

Rules (meta.json "rules"):
1. Trade two ETFs: IWO (Russell 2000 Growth) and IWN (Russell 2000 Value). The
   portfolio is long only and always fully invested, with no leverage, filter or
   stop.
2. At the last session of each month, compute each ETF's total return over the
   month just completed (this month-end adjusted close divided by the previous
   month-end adjusted close, minus 1). The spread is the IWN return minus the
   IWO return.
3. Inertia: if the spread is positive, set the target to 100% IWN and 0% IWO.
   If it is negative, set the target to 100% IWO and 0% IWN.
4. If the spread is exactly zero, keep the preceding target. Before any target
   exists, the portfolio is the initial mix of 50% IWO and 50% IWN.
5. The new target is traded at the next session's close and held until the next
   month's trade. There are no decisions within the month.

Implementation notes
* Month-end closes are the last close of each calendar month in the window.
* The engine's one forced initial decision is not a month-end, so no signal is
  computed there: it takes the initial 50/50 mix (rule 4), or keeps any
  position already held.
* "Keep the preceding target" is implemented as "no change" (None) when a
  position is held. A missing return is treated like a zero spread.
* lookback = 40 sessions always contains the previous month-end.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

GROWTH = "IWO"
VALUE = "IWN"
INITIAL_WEIGHT = 0.5


class Strategy(BaseStrategy):
    universe = ["IWO", "IWN"]
    rebalance = "M"
    lookback = 40

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if ctx.is_month_end:
            month_end = prices.groupby(prices.index.to_period("M")).last()
            if len(month_end) >= 2:
                returns = month_end.iloc[-1] / month_end.iloc[-2] - 1.0
                spread = float(returns[VALUE] - returns[GROWTH])
                if math.isfinite(spread):
                    if spread > 0.0:
                        return {VALUE: 1.0, GROWTH: 0.0}
                    if spread < 0.0:
                        return {GROWTH: 1.0, VALUE: 0.0}

        if ctx.holdings:
            return None
        return {GROWTH: INITIAL_WEIGHT, VALUE: INITIAL_WEIGHT}
