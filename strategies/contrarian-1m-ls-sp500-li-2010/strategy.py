"""Short-horizon contrarian long-short on S&P 500 stocks (China-inspired).

Paper: Li, B., Qiu, J. and Wu, Y. (2010), "Momentum and seasonality in Chinese
stock markets", working paper, University of Western Australia.

Rules (meta.json "rules"):
1. On the last session of each month, take the adjusted closes of the current
   S&P 500 members and compute each stock's return over the previous 21
   sessions (formation period J=1 month).
2. Drop stocks with missing prices over the window.
3. Rank stocks by that return. Long the bottom decile (losers) and short the
   top decile (winners).
4. Weights: +0.5 split equally across the long decile and -0.5 split equally
   across the short decile (gross 1.0, dollar-neutral).
5. Hold for one month (K=1), then recompute and fully rebalance at the next
   month-end. Trades fill at the next session's close.

Implementation notes
* The 21-session return is close[t] / close[t-21] - 1, so it needs the last 22
  rows. A stock with any NaN (or a non-positive price) in those 22 rows is
  dropped, as is any non-finite return.
* Decile size is floor(n / 10) stocks, at least 1, where n is the number of
  stocks with a valid return. With fewer than 2 valid stocks the portfolio is
  flat.
* Ties are broken deterministically: stocks are ordered by return, then by
  ticker.
* The engine's one forced first decision (two sessions before OOS_START) is
  not a month-end; the same rule is applied on that date.
* The full target is returned at every decision, so the portfolio is fully
  rebalanced each month-end; stocks not in either decile get weight 0.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION = 21          # sessions in the formation window
LEG_WEIGHT = 0.5        # gross weight per leg
DECILE = 10


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 30

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < FORMATION + 1:
            return {}
        window = prices.iloc[-(FORMATION + 1):]
        valid = window.notna().all() & (window > 0).all()
        window = window.loc[:, valid]
        if window.shape[1] < 2:
            return {}

        ret = window.iloc[-1] / window.iloc[0] - 1.0
        ret = ret[np.isfinite(ret.to_numpy(dtype=float))]
        n = len(ret)
        if n < 2:
            return {}

        # Deterministic order: by return, then by ticker.
        ranked = ret.sort_index().sort_values(kind="mergesort")
        k = max(1, n // DECILE)
        losers = list(ranked.index[:k])
        winners = list(ranked.index[-k:])

        out: dict[str, float] = {}
        for t in losers:
            out[str(t)] = LEG_WEIGHT / k
        for t in winners:
            out[str(t)] = -LEG_WEIGHT / k
        return out
