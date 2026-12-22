"""Seasonal risk-aversion rotation: SPY vs IEF.

Paper: Kamstra, M. J., Kramer, L. A., Levi, M. D. and Wermers, R. R. (2017),
"Seasonal Asset Allocation: Evidence from Mutual Fund Flows", Journal of
Financial and Quantitative Analysis 52(1), 71-109. doi:10.1017/s002210901600082x

Rules (meta.json "rules"):
1. Use the paper's monthly onset/recovery values (OR) by calendar month:
   Jan -5, Feb -21, Mar -42, Apr -21, May -5, Jun 0, Jul 3, Aug 15, Sep 38,
   Oct 30, Nov 8, Dec 1.
2. On the last session of each month, look up the OR value of the NEXT
   calendar month, call it x.
3. Set the SPY weight to -0.5 * x / 42 and the IEF weight to +0.5 * x / 42.
   In September, for example, SPY is -0.45 and IEF is +0.45. In March, SPY is
   +0.5 and IEF is -0.5.
4. Hold these weights through the next month and rebalance at the next
   month-end. Trades execute at the next session's close, per the engine.
5. Gross exposure never exceeds 1.0. The strategy is always invested in both
   ETFs except in June, when the weights are 0 and it holds cash.

Implementation notes
* The weights depend only on the calendar: "next month" is the calendar month
  after the decision date's month (December -> January). No price history is
  used; lookback is kept small.
* The engine's one forced initial decision (two sessions before OOS_START) is
  not a month-end. The same rule is applied there: it takes the OR of the month
  after the decision date's month, i.e. the month about to start.
* Max |x| is 42, so each leg is at most 0.5 and gross exposure at most 1.0.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

OR_BY_MONTH = {
    1: -5, 2: -21, 3: -42, 4: -21, 5: -5, 6: 0,
    7: 3, 8: 15, 9: 38, 10: 30, 11: 8, 12: 1,
}
SCALE = 0.5
OR_MAX = 42.0


class Strategy(BaseStrategy):
    universe = ["SPY", "IEF"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        next_month = ctx.date.month % 12 + 1
        x = float(OR_BY_MONTH[next_month])
        w = SCALE * x / OR_MAX
        return {"SPY": float(-w), "IEF": float(w)}
