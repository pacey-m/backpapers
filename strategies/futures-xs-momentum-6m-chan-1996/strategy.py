"""Six-month cross-sectional momentum across futures markets.

Paper: Chan, L. K. C., Jegadeesh, N. and Lakonishok, J. (1996), "Momentum
Strategies", The Journal of Finance 51(5), 1681-1713.
doi:10.1111/j.1540-6261.1996.tb05222.x
(The paper studies US stocks; applying the signal to futures is an extension.)

Rules (meta.json "rules"):
1. The universe is 19 futures: ES=F, NQ=F, ZN=F, ZB=F, CL=F, NG=F, GC=F, SI=F,
   HG=F, ZC=F, ZS=F, ZW=F, LE=F, HE=F, 6E=F, 6J=F, 6B=F, 6A=F and 6C=F (front
   contracts, back-adjusted).
2. Decide on the last session of each month.
3. For each market, take its month-end close (the last available close in each
   calendar month) and compute the six-month return: the current month-end close
   divided by the month-end close six months earlier, minus 1. No recent month or
   week is skipped.
4. A market is eligible only if it has both of these closes. Let N be the number
   of eligible markets and K the integer part of N/3 (K = 6 when all 19 are
   eligible). If N is less than 6, hold no positions.
5. Rank the eligible markets by six-month return, breaking ties by ticker in
   alphabetical order. Go long the K highest and short the K lowest.
6. Each long position has a notional weight of +1/K of NAV and each short
   position -1/K, so the long side totals 100%, the short side 100% and gross
   exposure 200%. All other markets have weight 0.
7. There is no volatility scaling. Positions are held until the next month-end,
   when the ranking is redone and weights are reset.

Implementation notes
* Month-end closes are the last non-NaN close of each calendar month in the
  window, up to and including the decision date. A market with no price in the
  current month, or none in the month six months earlier, is ineligible. A
  return that is not finite also makes a market ineligible.
* The engine's one forced initial decision is not a month-end; there the latest
  close of the current month stands in for the month-end close.
* Ties: a single ranking by return (highest first), with equal returns ordered
  alphabetically by ticker. Longs are the first K, shorts the last K.
* Weights are multiplied by 0.999999 so that floating-point rounding cannot push
  gross exposure above the 200% limit.
* lookback = 170 sessions always covers the seven calendar months needed.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MOMENTUM_MONTHS = 6
MIN_ELIGIBLE = 6
BUCKETS = 3
SIDE_EXPOSURE = 0.999999


class Strategy(BaseStrategy):
    universe = [
        "ES=F", "NQ=F", "ZN=F", "ZB=F", "CL=F", "NG=F", "GC=F", "SI=F", "HG=F",
        "ZC=F", "ZS=F", "ZW=F", "LE=F", "HE=F", "6E=F", "6J=F", "6B=F", "6A=F",
        "6C=F",
    ]
    rebalance = "M"
    lookback = 170

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        current = ctx.date.to_period("M")
        closes = month_end.reindex([current - MOMENTUM_MONTHS, current])
        returns = closes.iloc[1] / closes.iloc[0] - 1.0

        eligible = {t: float(returns[t]) for t in self.universe if np.isfinite(returns[t])}
        if len(eligible) < MIN_ELIGIBLE:
            return {}

        k = len(eligible) // BUCKETS
        ranked = sorted(eligible, key=lambda t: (-eligible[t], t))
        size = SIDE_EXPOSURE / k
        target = {t: size for t in ranked[:k]}
        target.update({t: -size for t in ranked[-k:]})
        return target
