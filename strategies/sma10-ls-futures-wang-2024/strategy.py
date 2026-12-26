"""Long-short 10-month moving-average timing on diversified futures.

Paper: Wang, K. P. (2024), "How Meb Faber Timing Model Inspired Improving
Portfolio Construction in China", Advances in Economics Management and
Political Sciences 72. doi:10.54254/2754-1169/72/20240658

Rules (meta.json "rules"):
1. Universe: twelve front-month futures: ZN=F, ZB=F, CL=F, NG=F, GC=F, HG=F,
   ZC=F, ZS=F, LE=F, 6E=F, 6J=F and 6A=F, using the engine's back-adjusted daily
   settlement prices.
2. Decide on the last session of each month.
3. For each market, take the month-end price (the last available daily price in
   each calendar month) for the current month and the nine preceding months, and
   compute their simple average (10 values, including the current one).
4. If the current month-end price is above that average, set the market's weight
   to +1/12 of NAV (long notional).
5. If the current month-end price is below the average, set the weight to -1/12
   of NAV (short notional). If it equals the average, set the weight to 0.
6. A market with fewer than 10 month-end prices gets weight 0. The other markets
   keep their 1/12 weights and are not scaled up.
7. Gross exposure is therefore at most 100% of NAV. There is no volatility
   scaling, stop-loss or leverage beyond this, and positions are held until the
   next month-end decision.

Implementation notes
* Month-end prices are the last non-missing price of each calendar month in the
  window, including the month of the decision date. All 10 of the latest months
  must have a price, otherwise the market's weight is 0.
* The engine's one forced initial decision is usually not a month-end; there the
  latest price stands in for the current month-end price.
* Prices are compared with the average directly (no logs), because a
  back-adjusted series need not be positive.
* Target weights for all twelve markets are returned at every decision.
* lookback = 260 sessions (about 12 months) always covers the 10 months needed.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SMA_MONTHS = 10
SLICE = 1.0 / 12.0


class Strategy(BaseStrategy):
    universe = [
        "ZN=F", "ZB=F", "CL=F", "NG=F", "GC=F", "HG=F",
        "ZC=F", "ZS=F", "LE=F", "6E=F", "6J=F", "6A=F",
    ]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        recent = month_end.iloc[-SMA_MONTHS:]

        target: dict[str, float] = {}
        for ticker in self.universe:
            values = recent[ticker]
            weight = 0.0
            if int(values.count()) == SMA_MONTHS:
                price = float(values.iloc[-1])
                average = float(values.mean())
                if price > average:
                    weight = SLICE
                elif price < average:
                    weight = -SLICE
            target[ticker] = weight
        return target
