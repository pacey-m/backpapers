"""Small-minus-big size spread balanced across value groups (ETF proxy).

Paper: Karki, D. and Ghimire, B. (2016), "Explaining Stock Returns in Nepal:
Application of Single and Multi-factor models", Journal of Finance and
Investment Analysis 5(3), 59-77.
https://ideas.repec.org/a/spt/fininv/v5y2016i3f5_3_3.html

Rules (meta.json "rules"):
1. Define two size groups. The paper splits stocks at the median market
   capitalisation into small and big; we use the Russell 2000 style ETFs for
   small and the Russell 1000 style ETFs for big.
2. Within each size group, use three book-to-market portfolios. The paper's low
   (bottom 30%), middle (40%) and high (top 30%) groups are proxied by the
   growth, whole-index and value ETFs: IWO, IWM and IWN for small, and IWF, IWB
   and IWD for big.
3. Form the size spread as the simple average of the three small portfolios
   minus the simple average of the three big ones: weight +1/3 in each of IWN,
   IWM and IWO, and -1/3 in each of IWD, IWB and IWF (100% long, 100% short).
4. At the last session of each month, reset all six positions to these weights,
   matching the paper's monthly factor returns.
5. Hold the spread at all times, with no timing signal, filter, stop or
   volatility scaling. It is always long small and short big.

Implementation notes
* 1/3 is written as 0.333333 so that floating-point rounding cannot push the
  gross exposure above the limit of 2.
* The weights are fixed, so no price history is used (lookback = 1). The engine
  only calls the strategy once every ETF has a price.
* The engine's one forced initial decision, before the reporting start, is not a
  month-end; the same weights are returned there, so the spread is held from the
  start.
* Borrow costs on the short positions and on leverage are charged by the engine.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SMALL = ["IWN", "IWM", "IWO"]
BIG = ["IWD", "IWB", "IWF"]
LEG_WEIGHT = 0.333333


class Strategy(BaseStrategy):
    universe = ["IWN", "IWM", "IWO", "IWD", "IWB", "IWF"]
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        long_leg = {ticker: LEG_WEIGHT for ticker in SMALL}
        short_leg = {ticker: -LEG_WEIGHT for ticker in BIG}
        return {**long_leg, **short_leg}
