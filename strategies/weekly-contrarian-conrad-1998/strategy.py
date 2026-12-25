"""Weekly contrarian long-short in S&P 500 stocks.

Paper: Conrad, J. S. and Kaul, G. (1998), "An Anatomy of Trading Strategies",
Review of Financial Studies 11(3), 489-519. doi:10.1093/rfs/11.3.489

Rules (meta.json "rules"):
1. Rebalance on the last session of each week, using that day's S&P 500 members.
2. For each member, compute the one-week return: the adjusted close on the
   decision date divided by the adjusted close on the last session of the
   previous calendar week, minus 1.
3. A stock is eligible only if both of those closes exist. If fewer than 100
   stocks are eligible, hold no positions.
4. Compute the equal-weighted average one-week return of all eligible stocks,
   and each stock's gap d = its return minus that average.
5. Set each stock's raw weight to -d, so stocks below the average are bought and
   stocks above it are shorted, in proportion to the size of the gap.
6. Scale the positive raw weights so they sum to +100% of NAV, and separately
   scale the negative raw weights so they sum to -100% of NAV (gross exposure
   200%, net zero). Stocks that are not eligible get zero weight.
7. If all eligible returns are identical, so that either side is empty, hold no
   positions.
8. Hold the positions until the next weekly rebalance, when all weights are
   recomputed from scratch.

Implementation notes
* The members on the decision date are the columns of ``prices``.
* Calendar weeks run Monday to Sunday (the same grouping as ISO weeks). The
  previous week's close is the last row dated before the decision date's week.
  Missing closes are not forward-filled.
* The engine's forced first decision may fall mid-week; the return then runs
  from the previous week's last close to that decision date's close.
* Every call returns a full target (zero for all other names), so old positions
  are closed. If there is no previous-week close, all weights are zero.
* Each side is scaled to 1 minus 1e-12, only so that floating-point rounding
  cannot push gross exposure above the engine's limit of 2.
* lookback = 10 sessions always reaches the previous week's last session.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MIN_ELIGIBLE = 100
SIDE_GROSS = 1.0 - 1e-12


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "W"
    lookback = 10

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {ticker: 0.0 for ticker in prices.columns}

        weeks = prices.index.to_period("W-SUN")
        earlier = prices.loc[weeks < weeks[-1]]
        if earlier.empty:
            return target

        returns = prices.iloc[-1] / earlier.iloc[-1] - 1.0
        returns = returns[np.isfinite(returns)]
        if len(returns) < MIN_ELIGIBLE or returns.max() == returns.min():
            return target

        raw = -(returns - returns.mean())
        longs = raw[raw > 0.0]
        shorts = raw[raw < 0.0]
        if longs.empty or shorts.empty:
            return target

        long_weights = longs / longs.sum() * SIDE_GROSS
        short_weights = shorts / -shorts.sum() * SIDE_GROSS
        for ticker, weight in pd.concat([long_weights, short_weights]).items():
            target[ticker] = float(weight)
        return target
