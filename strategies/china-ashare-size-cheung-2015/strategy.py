"""Size premium in China A-shares (small minus large).

Paper: Cheung, C., Hoguet, G. R. and Ng, S. (2015), "Value, Size, Momentum,
Dividend Yield, and Volatility in China's A-Share Market", The Journal of
Portfolio Management 41(5). doi:10.3905/jpm.2015.41.5.057

Rules (meta.json "rules"):
1. Instruments: ASHS (A-share small caps) and ASHR (A-share large caps).
2. Decide on the last session of each month.
3. If both ETFs have a valid adjusted close on the decision date, set the target
   weight of ASHS to +0.50 (long) and of ASHR to -0.50 (short), as fractions of
   NAV.
4. There is no timing signal or volatility scaling: the same long-short target is
   restored at every month-end, and positions drift with prices in between.
5. If either ETF has no valid close on the decision date, hold no position.
6. The rest of the capital stays in cash. Gross exposure is 100% of NAV and net
   exposure is zero at each rebalance.

Implementation notes
* A "valid" close is read as a finite, positive number in the decision date's row.
* "Hold no position" is read as zero weight in both ETFs, closing any open legs.
* The engine's one forced initial decision, two sessions before OOS_START, is
  not a month-end; the same target is set there.
* No history is needed beyond the decision date's close, so lookback = 1.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SMALL_CAP = "ASHS"
LARGE_CAP = "ASHR"
LEG_WEIGHT = 0.50


class Strategy(BaseStrategy):
    universe = ["ASHS", "ASHR"]
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices.iloc[-1]
        valid = all(
            math.isfinite(close[t]) and close[t] > 0.0 for t in self.universe
        )
        if not valid:
            return {SMALL_CAP: 0.0, LARGE_CAP: 0.0}
        return {SMALL_CAP: LEG_WEIGHT, LARGE_CAP: -LEG_WEIGHT}
