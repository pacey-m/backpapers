"""Sparse long-window moving average timing on the Dow (DIA).

Paper: Chang, C.-L., Ilomäki, J., Laurila, H. and McAleer, M. (2018), "Long Run
Returns Predictability and Volatility with Moving Averages", Risks 6(4), 105.
doi:10.3390/risks6040105

Rules (meta.json "rules"):
1. Universe: DIA only. Decide every session (rebalance D) using adjusted closes.
2. Let P0 be the close on the decision date t. Build a sparse moving average
   from the 28 closes at t, t-22, t-44, ..., t-594 sessions (every 22nd session,
   about 600 sessions of window). Take the simple mean of these 28 closes.
3. If P0 is above the sparse moving average, the target weight in DIA is +1.0
   (fully invested).
4. Otherwise the target weight is 0 (all cash, no interest earned).
5. No shorting and no leverage. The target executes at the next session's close,
   as the engine does.
6. Do nothing until at least 595 sessions of history exist. The strategy is
   expected to be in cash roughly 20-30% of the time.

Implementation notes
* The sampled closes are taken by position on the DIA series: rows -1, -23,
  -45, ..., -1-22*27 (28 points; the oldest is t-594, so 595 rows are needed).
* lookback = 600 sessions, enough for the 595 rows. The engine fills the
  lookback before the first decision, so the short-history branch is only a
  safeguard: "do nothing" is read as holding no position (weight 0), which is
  the same as doing nothing when nothing is held yet.
* A NaN or non-positive value among the sampled closes is treated as "no
  signal" and gives weight 0.
* The target weight (1.0 or 0.0) is returned every session, as the rules state.
  A fully invested position stays at 100% of NAV as it drifts, so re-sending
  1.0 does not cause rebalancing trades.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "DIA"
N_POINTS = 28
STEP = 22
MIN_ROWS = 1 + STEP * (N_POINTS - 1)  # 595


class Strategy(BaseStrategy):
    universe = ["DIA"]
    rebalance = "D"
    lookback = 600

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices[TICKER]
        if len(close) < MIN_ROWS:
            return {TICKER: 0.0}
        positions = [-1 - STEP * k for k in range(N_POINTS)]
        sampled = close.iloc[positions].to_numpy(dtype=float)
        if not np.all(np.isfinite(sampled)) or np.any(sampled <= 0.0):
            return {TICKER: 0.0}
        p0 = float(sampled[0])
        sparse_ma = float(sampled.mean())
        return {TICKER: 1.0 if p0 > sparse_ma else 0.0}
