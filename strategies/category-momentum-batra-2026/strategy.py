"""Large-cap momentum winners minus losers (S&P 500).

Paper: Batra, A. (2026), "How Do Different Stock Strategies Perform Compared
to the Overall Stock Market?", SSRN working paper. doi:10.2139/ssrn.7677539

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date (point-in-time), using
   adjusted daily closes.
2. Decide on the last session of each month.
3. For each stock with enough history, compute the return from the close 252
   sessions ago to the close 21 sessions ago (12-1 momentum).
4. Rank stocks by this return. Go long the top 10% (equal weight, total long
   weight 1.0) and short the bottom 10% (equal weight, total short weight -1.0).
5. Gross exposure is 2.0 and net exposure is 0. Hold until the next month-end
   rebalance, then recompute.

Implementation notes
* "Close 252 sessions ago" is prices.iloc[-253] and "close 21 sessions ago" is
  prices.iloc[-22] (the decision date's close is iloc[-1]), so at least 253 rows
  are needed. lookback = 260 leaves a small margin.
* A stock is eligible only if both of those closes are finite and positive
  (this skips stocks with fewer than 253 sessions of history and stocks with
  NaN at either end of the lookback).
* If fewer than 50 stocks are eligible, no positions are held.
* Each tail holds floor(0.1 * N) stocks (minimum 1), N = number of eligible
  stocks. Ties are broken deterministically by ticker (alphabetical first).
* The engine's forced first decision is not a month-end; the same rule is
  applied there with the latest close as the decision date.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

START_LAG = 252     # sessions back for the start of the momentum window
SKIP = 21           # sessions back for the end of the momentum window
TAIL_FRACTION = 0.10
MIN_ELIGIBLE = 50
SIDE_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < START_LAG + 1:
            return {}
        start = prices.iloc[-(START_LAG + 1)]
        end = prices.iloc[-(SKIP + 1)]
        valid = (
            np.isfinite(start.to_numpy(dtype=float))
            & np.isfinite(end.to_numpy(dtype=float))
            & (start.to_numpy(dtype=float) > 0.0)
            & (end.to_numpy(dtype=float) > 0.0)
        )
        mom = (end[valid] / start[valid] - 1.0).astype(float)
        mom = mom[np.isfinite(mom.to_numpy())]
        n = len(mom)
        if n < MIN_ELIGIBLE:
            return {}

        k = max(1, int(math.floor(TAIL_FRACTION * n)))
        mom = mom.sort_index()  # alphabetical order for stable tie-breaking
        winners = (-mom).sort_values(kind="mergesort").index[:k]
        losers = mom.sort_values(kind="mergesort").index[:k]

        w = SIDE_WEIGHT / k
        out: dict[str, float] = {str(t): float(w) for t in winners}
        for t in losers:
            out[str(t)] = float(-w)
        return out
