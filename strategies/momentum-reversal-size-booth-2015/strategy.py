"""Long-short price momentum on S&P 500 stocks (momentum-reversal paper).

Paper: Booth, G. G., Fung, H.-G. and Leung, W. K. (2015), "A risk-return
explanation of the momentum-reversal 'anomaly'", Journal of Empirical Finance.
doi:10.1016/j.jempfin.2015.10.007

Rules (meta.json "rules"):
1. Universe: the S&P 500 members on each decision date.
2. Decide on the last session of each month.
3. For each stock, compute the return from the close 252 sessions ago to the
   close 21 sessions ago, which skips the most recent month. Exclude stocks
   with missing prices over that window.
4. Rank stocks by this return. Go long the top 10% (decile) with equal weights
   summing to +0.5, and short the bottom 10% with equal weights summing to
   -0.5. Gross exposure is 1.0.
5. Hold until the next month-end, then recompute. There are no stops. Cash
   earns nothing.

Implementation notes
* "Close 252 sessions ago" is prices.iloc[-253] and "close 21 sessions ago" is
  prices.iloc[-22] (the decision date's close is iloc[-1]), so lookback = 253.
* A stock is rankable only if it has a price on every session from 252 to 21
  sessions ago (no NaN) and a positive starting price; others are skipped.
* From the extraction notes: if fewer than 50 stocks are rankable, hold cash.
  Decile size = floor(N / 10), at least 1.
* Ties in the return are broken deterministically by ticker (alphabetical).
* The engine's forced first decision is not a month-end; the same rule is
  applied there using the latest available closes.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

START_LAG = 252   # sessions ago: start of the formation window
END_LAG = 21      # sessions ago: end of the formation window (skip a month)
DECILE = 0.10
LEG_WEIGHT = 0.5
MIN_STOCKS = 50


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = START_LAG + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < START_LAG + 1:
            return {}
        window = prices.iloc[-(START_LAG + 1):-END_LAG]
        complete = window.notna().all()
        start = window.iloc[0]
        end = window.iloc[-1]
        valid = complete & (start > 0)
        ret = (end[valid] / start[valid] - 1.0).astype(float)
        ret = ret[np.isfinite(ret.to_numpy())]

        n = len(ret)
        if n < MIN_STOCKS:
            return {}
        k = max(int(n * DECILE), 1)

        ordered = ret.sort_index()
        longs = ordered.sort_values(ascending=False, kind="mergesort").index[:k]
        shorts = ordered.sort_values(ascending=True, kind="mergesort").index[:k]

        out: dict[str, float] = {}
        for t in longs:
            out[str(t)] = LEG_WEIGHT / k
        for t in shorts:
            out[str(t)] = -LEG_WEIGHT / k
        return out
