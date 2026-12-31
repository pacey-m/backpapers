"""Synthetic infrastructure: covered calls plus inflation-linked bonds.

Paper: Bird, R., Liem, H. and Thorp, S. (2012), "Infrastructure: Real Assets and
Real Returns", European Financial Management. doi:10.1111/j.1468-036x.2012.00650.x

Rules (meta.json "rules"):
1. Trade two ETFs: PBP, standing for the covered-call (buy-write) index on the
   S&P 500, and TIP, standing for the US inflation-linked bond index. XLU stands
   for the US listed infrastructure and utilities index; it is used only in the
   estimation and its weight is always 0.
2. At the last session of each month, take the month-end adjusted closes of XLU,
   PBP and TIP for every month-end in the available history, including the
   current one, and compute monthly log returns. The estimation window lengthens
   as months are added, up to the engine's limit of about 700 sessions.
3. At least 30 monthly returns are needed to estimate the weights; with fewer,
   hold nothing.
4. Regress the XLU monthly returns on the PBP and TIP monthly returns, with no
   intercept and the two weights summing to 1 (our choice). This gives
   w = sum(x*y) / sum(x*x), where x = r_PBP - r_TIP and y = r_XLU - r_TIP.
   Limit w to the range 0 to 1 (our choice).
5. Hold weight w in PBP and 1 - w in TIP for the following month, then
   re-estimate and reset the weights at the next month-end. The authors report
   that the mix settles near half in each.

Implementation notes
* A month-end close is the close on the last session of each calendar month in
  the window. The first month may be partial, but its month-end close is valid.
  Months where any of the three prices is missing are dropped.
* The decision date's close is the current month-end. (The engine's one forced
  initial decision is not a month-end; there the latest close stands in for it.)
* lookback = 700 sessions: the window is all the history passed in, so it grows
  until it reaches this length and then rolls.
* If sum(x*x) is zero, w = 0.5.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

CALL_FUND = "PBP"
BOND_FUND = "TIP"
TARGET = "XLU"
MIN_RETURNS = 30
DEFAULT_WEIGHT = 0.5


class Strategy(BaseStrategy):
    universe = ["PBP", "TIP", "XLU"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        is_last_of_month = ~prices.index.to_period("M").duplicated(keep="last")
        month_end = prices.loc[is_last_of_month, self.universe].dropna()
        returns = np.log(month_end).diff().iloc[1:]
        if len(returns) < MIN_RETURNS:
            return {CALL_FUND: 0.0, BOND_FUND: 0.0, TARGET: 0.0}

        x = returns[CALL_FUND] - returns[BOND_FUND]
        y = returns[TARGET] - returns[BOND_FUND]
        sum_xx = float((x * x).sum())
        if sum_xx > 0.0:
            w = min(max(float((x * y).sum()) / sum_xx, 0.0), 1.0)
        else:
            w = DEFAULT_WEIGHT
        return {CALL_FUND: w, BOND_FUND: 1.0 - w, TARGET: 0.0}
