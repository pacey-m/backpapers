"""Volatility timing across futures markets.

Paper: Foran, J. and O'Sullivan, N. (2017), "Mutual fund skill in timing market
volatility and liquidity", International Journal of Finance & Economics.
doi:10.1002/ijfe.1580
The paper studies UK mutual funds and does not propose this trading rule. The
rules below are a mechanical version of its volatility-timing idea.

Rules (meta.json "rules"):
1. The portfolio has ten equal slices of 10% notional exposure, one each for
   ES=F, ZN=F, CL=F, GC=F, HG=F, ZC=F, ZS=F, LE=F, 6E=F and 6J=F.
2. Decide on the last session of each month, separately for each market, using
   only data up to and including that day.
3. Compute the market's daily simple returns from its back-adjusted closes, over
   all the history available to the strategy (up to about 700 sessions), after
   dropping missing prices.
4. Compute an exponentially weighted variance of those returns with decay 0.94:
   v(t) = 0.94 * v(t-1) + 0.06 * r(t)^2, with no mean subtracted and v started
   at the first squared return. The daily volatility is the square root of v(t).
5. Compute the normal level as the simple average of the last 504 daily
   volatility values, including the decision day's.
6. If the decision day's volatility is less than or equal to the normal level,
   hold the market long with weight +0.10. Otherwise its weight is 0.
7. A market with fewer than 564 daily returns available (504 for the average
   plus 60 to let the estimate settle) has weight 0.
8. Flat slices are not redistributed to other markets, so gross exposure ranges
   from 0% to 100% of NAV. There are no short positions.

Implementation notes
* lookback = 700 sessions gives up to 699 daily returns per market.
* Missing prices are dropped market by market before returns are computed. The
  "decision day's" volatility is then the one from the market's latest price.
* All ten weights are returned at every decision, with 0 for flat markets.
* The engine's one forced initial decision before the out-of-sample start is
  usually not a month-end; the same rule is applied to the data up to that day.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SLICE = 0.10
DECAY = 0.94
NORMAL_WINDOW = 504
SETTLE_RETURNS = 60
MIN_RETURNS = NORMAL_WINDOW + SETTLE_RETURNS


class Strategy(BaseStrategy):
    universe = ["ES=F", "ZN=F", "CL=F", "GC=F", "HG=F",
                "ZC=F", "ZS=F", "LE=F", "6E=F", "6J=F"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        return {ticker: self._weight(prices[ticker]) for ticker in self.universe}

    def _weight(self, closes: pd.Series) -> float:
        returns = closes.dropna().pct_change().dropna()
        if len(returns) < MIN_RETURNS:
            return 0.0
        variance = (returns ** 2).ewm(alpha=1.0 - DECAY, adjust=False).mean()
        volatility = np.sqrt(variance)
        normal = float(volatility.iloc[-NORMAL_WINDOW:].mean())
        current = float(volatility.iloc[-1])
        return SLICE if current <= normal else 0.0
