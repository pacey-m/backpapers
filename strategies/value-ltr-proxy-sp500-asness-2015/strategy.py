"""Systematic value via a long-term reversal proxy, S&P 500 long-short.

Paper: Asness, C. S., Frazzini, A., Israel, R. and Moskowitz, T. J. (2015),
"Fact, Fiction, and Value Investing", The Journal of Portfolio Management
42(1), 34-52. doi:10.3905/jpm.2015.42.1.034

Rules (meta.json "rules"):
1. Decision date: last session of each month, using adjusted closes of the
   S&P 500 members on that date.
2. For each stock with a full price history, compute the long-term return as
   close[t-21] / close[t-480] - 1. This skips the most recent ~1 month to avoid
   short-term reversal.
3. Rank stocks by this return. The value (cheap) group is the lowest quintile
   and the growth (expensive) group is the highest quintile.
4. Weights: equal-weight long the cheap quintile summing to +0.5, and
   equal-weight short the expensive quintile summing to -0.5. Gross exposure
   is 1 and net exposure is 0.
5. Hold until the next month-end, then recompute. Stocks lacking enough
   history are excluded.

Implementation notes
* The decision date t is the last row of ``prices``; close[t-21] is row -22 and
  close[t-480] is row -481, so lookback = 481 sessions (within the index
  universe's ~500-session limit).
* "Full price history" is read as having a valid (non-NaN, positive) close at
  both t-480 and t-21; other stocks are excluded.
* If fewer than 50 stocks qualify, the portfolio is flat (all zeros).
* Each quintile holds int(n * 0.2) names, n = number of qualifying stocks.
  Ties in the return are broken by ticker (alphabetical) for determinism.
* The engine's forced first decision is not a month-end; the same rule is
  applied there with the latest close as t.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SKIP = 21
HORIZON = 480
QUINTILE = 0.2
LEG_GROSS = 0.5
MIN_STOCKS = 50


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = HORIZON + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < HORIZON + 1:
            return {}
        recent = prices.iloc[-(SKIP + 1)]
        start = prices.iloc[-(HORIZON + 1)]
        ok = recent.notna() & start.notna() & (start > 0) & (recent > 0)
        ret = (recent[ok] / start[ok] - 1.0).astype(float)
        ret = ret[np.isfinite(ret)]
        n = len(ret)
        k = int(n * QUINTILE)
        if n < MIN_STOCKS or k < 1:
            return {}

        ranked = (
            pd.DataFrame({"ticker": ret.index.astype(str), "ret": ret.to_numpy()})
            .sort_values(["ret", "ticker"], kind="mergesort")
        )
        cheap = list(ranked["ticker"].iloc[:k])
        expensive = list(ranked["ticker"].iloc[-k:])

        out: dict[str, float] = {}
        for t in cheap:
            out[t] = LEG_GROSS / k
        for t in expensive:
            out[t] = -LEG_GROSS / k
        return out
