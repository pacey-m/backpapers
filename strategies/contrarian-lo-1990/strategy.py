"""Weekly cross-sectional contrarian (Lo-MacKinlay).

Paper: Lo, A. W. and MacKinlay, A. C. (1990), "When are Contrarian Profits Due to
Stock Market Overreaction?", Review of Financial Studies 3(2), 175-205.
doi:10.3386/w2977

Rules (meta.json "rules"):
1. Universe: the members of the S&P 500 on the decision date. Decide on the last
   session of each week.
2. For each member, compute its one-week return r_i as the adjusted close on the
   decision date divided by the adjusted close on the last session of the
   previous week, minus 1. Leave out any stock missing either close.
3. Compute the market return r_m as the equal-weighted average of r_i across all
   eligible stocks.
4. Give each stock a raw score s_i = -(r_i - r_m), so that stocks below the
   average are bought and stocks above it are sold short.
5. Set the weight of each stock to s_i divided by the sum of positive scores for
   longs (s_i > 0), and to s_i divided by the sum of the absolute values of
   negative scores for shorts (s_i < 0). The long side then totals +100% of NAV
   and the short side -100% (gross exposure 200%, net zero).
6. Hold the positions until the next weekly decision, then recompute all weights.
   Stocks that are no longer eligible get zero weight.
7. If there are fewer than 50 eligible stocks, or either side has a zero total
   score, hold no positions.

Implementation notes
* "Week" is the calendar (Monday to Sunday, i.e. ISO) week. The previous close is
  the last row of the week before the decision date's week, so holiday weeks are
  handled. Missing prices are not forward-filled.
* The engine's one forced initial decision may not be a week-end; there the
  latest close stands in for the week's last close.
* Weights are multiplied by 0.999999 only so that floating-point rounding cannot
  push gross exposure above the 200% limit.
* Returning {} closes every position. lookback = 10 sessions always covers the
  whole previous week.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MIN_STOCKS = 50
ROUNDING_GUARD = 0.999999


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "W"
    lookback = 10

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        weeks = prices.index.to_period("W")
        previous_week = prices.loc[weeks == weeks[-1] - 1]
        if previous_week.empty:
            return {}

        returns = prices.iloc[-1] / previous_week.iloc[-1] - 1.0
        returns = returns[np.isfinite(returns)]
        if len(returns) < MIN_STOCKS:
            return {}

        scores = -(returns - returns.mean())
        longs = scores[scores > 0.0]
        shorts = scores[scores < 0.0]
        long_total = float(longs.sum())
        short_total = float(shorts.abs().sum())
        if long_total <= 0.0 or short_total <= 0.0:
            return {}

        weights = pd.concat([longs / long_total, shorts / short_total]) * ROUNDING_GUARD
        return {ticker: float(weight) for ticker, weight in weights.items()}
