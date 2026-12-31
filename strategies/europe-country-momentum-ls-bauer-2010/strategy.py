"""European size premium: small caps minus large caps.

Paper: Bauer, R. M. M. J., Cosemans, M. and Schotman, P. C. (2010),
"Conditional Asset Pricing and Stock Market Anomalies in Europe", European
Financial Management 16(2), 165-190. doi:10.1111/j.1468-036x.2008.00453.x

Rules (meta.json "rules"):
1. At each month-end, hold +100% of NAV in IEUS, our proxy for the paper's
   smallest size quintile of European stocks.
2. At the same time, hold -100% of NAV in IEV, our proxy for the paper's largest
   size quintile, so the position is the small-minus-big return spread with equal
   money on each side.
3. Reset both legs to these weights at every month-end. There is no timing
   signal, filter, stop or volatility scaling, and the position is always on.

Implementation notes
* The target weights are constant, so no price history is used (lookback = 1).
  The engine never passes a missing price to a daily strategy of this kind.
* The engine's one forced initial decision, which need not be a month-end, gets
  the same weights, so the position is on from the start of the backtest.
* Gross exposure is 2.0 at each reset, equal to the engine's limit. Between
  month-ends the two legs drift with their prices.
* The folder id mentions country momentum, but the name and rules in meta.json
  describe a size spread. This file follows the rules.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SMALL_CAP = "IEUS"
LARGE_CAP = "IEV"
LEG_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["IEUS", "IEV"]
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        return {SMALL_CAP: LEG_WEIGHT, LARGE_CAP: -LEG_WEIGHT}
