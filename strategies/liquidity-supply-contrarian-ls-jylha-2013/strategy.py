"""Weekly contrarian long-short as liquidity provision.

Paper: Jylhä, P., Rinne, K. and Suominen, M. (2013), "Do Hedge Funds Supply or
Demand Liquidity?", Review of Finance 18(4), 1259-1298. doi:10.1093/rof/rft033

Rules (meta.json "rules"):
1. Decision on the last session of each week, using the adjusted closes of that
   day's S&P 500 members.
2. For each stock compute the return over the last 5 sessions (close today /
   close 5 sessions ago - 1). Exclude stocks with missing prices over that window.
3. Rank stocks by this return. Long the 20% with the lowest return (losers),
   short the 20% with the highest return (winners).
4. Weights are equal within each leg: +0.5 total on the long leg and -0.5 on the
   short leg (gross exposure 1, dollar neutral).
5. Hold until the next weekly rebalance, then recompute all weights.

Implementation notes
* "Missing prices over that window" means any NaN (or non-positive price) in the
  last 6 closes (today and the 5 sessions before). Only stocks with a full
  6-close window are ranked.
* Each leg holds floor(20% x number of ranked stocks) names. If fewer than 10
  stocks qualify, no positions are held (from the extraction notes).
* Ties in the 5-session return are broken by ticker (alphabetical) so the result
  is deterministic.
* The engine's forced first decision is not a week-end; the same rule is applied
  to the latest 6 closes there.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

HORIZON = 5          # sessions in the return window
QUANTILE = 0.20      # fraction of ranked stocks in each leg
LEG_GROSS = 0.5      # total weight per leg
MIN_STOCKS = 10      # below this, hold nothing


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "W"
    lookback = 10

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < HORIZON + 1:
            return {}
        window = prices.iloc[-(HORIZON + 1):]
        valid = window.notna().all() & (window > 0).all()
        window = window.loc[:, valid]
        if window.shape[1] < MIN_STOCKS:
            return {}

        ret = window.iloc[-1] / window.iloc[0] - 1.0
        ret = ret[pd.Series(ret).apply(lambda x: x == x and abs(x) != float("inf"))]
        if len(ret) < MIN_STOCKS:
            return {}

        # Ascending by return, ties broken by ticker.
        ranked = ret.sort_index().sort_values(kind="mergesort")
        n = int(len(ranked) * QUANTILE)
        if n < 1:
            return {}

        losers = list(ranked.index[:n])
        winners = list(ranked.index[-n:])
        w = LEG_GROSS / n
        out: dict[str, float] = {str(t): float(w) for t in losers}
        for t in winners:
            out[str(t)] = float(-w)
        return out
