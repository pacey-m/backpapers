"""One-day cross-sectional reversal, S&P 500 decile long-short.

Paper: Chu, X. and Song, S. (2023), "Cross-sectional reversal of intraday
returns and investor heterogeneity in an emerging market", Borsa Istanbul
Review. doi:10.1016/j.bir.2023.01.002

Rules (meta.json "rules"):
1. Universe: the point-in-time S&P 500 members on each decision date. Decide
   every session (D).
2. On each decision date t, compute each member's one-day return as
   close(t)/close(t-1)-1, using adjusted closes. Drop stocks with a missing
   close on either day.
3. Rank the remaining stocks by this return. The bottom 10% (worst, at least
   1 stock) is the long leg and the top 10% (best) is the short leg.
4. Weights: each long stock gets +0.5/N_long and each short stock gets
   -0.5/N_short, so the book is dollar-neutral with gross exposure 1.0. All
   other stocks get 0.
5. Trades execute at the next session's close under the standard engine. The
   whole portfolio is re-formed every day, so there is no holding-period logic.

Implementation notes
* Only the last two rows of ``prices`` are used. Stocks whose return is not
  finite (missing close, or a non-positive previous close) are dropped.
* Decile size = 10% of the valid stocks rounded to the nearest integer
  (halves round up), with a minimum of 1 per leg. Both legs have the same size.
* Safeguard from the extraction notes: if fewer than 20 stocks have a valid
  return (or there are fewer than two rows), the strategy holds nothing.
* Ties in the ranking are broken by ticker (alphabetical) via a stable sort
  on a ticker-sorted series, so the output is deterministic.
* Stocks not in either leg are left out of the result and so get weight 0;
  the portfolio is returned in full every day.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

DECILE = 0.10
LEG_GROSS = 0.5
MIN_STOCKS = 20


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < 2:
            return {}
        prev = prices.iloc[-2].astype(float)
        last = prices.iloc[-1].astype(float)
        prev = prev.where(prev > 0.0)
        ret = (last / prev - 1.0).replace([np.inf, -np.inf], np.nan).dropna()
        n = len(ret)
        if n < MIN_STOCKS:
            return {}

        k = max(1, int(math.floor(DECILE * n + 0.5)))
        ranked = ret.sort_index().sort_values(kind="mergesort")
        longs = list(ranked.index[:k])
        shorts = list(ranked.index[-k:])

        out: dict[str, float] = {}
        for t in longs:
            out[str(t)] = LEG_GROSS / len(longs)
        for t in shorts:
            out[str(t)] = -LEG_GROSS / len(shorts)
        return out
