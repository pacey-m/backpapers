"""Sparse 7-day-sampled 200-day moving average timing on Bitcoin.

Paper: Chang, C.-L., Ilomaki, J., Laurila, H. and McAleer, M. J. (2018),
"Long Run Returns Predictability and Volatility with Moving Averages",
Risks 6(4), 105. doi:10.3390/risks6040105

Rules (meta.json "rules"):
1. Instrument: BTC-USD only, on the crypto calendar (every UTC day is a
   session). Rebalance daily.
2. At each daily decision, take the current close P0 and the closes 7, 14,
   ..., 196 days earlier (lags 0, 7, 14, ..., 196, which gives 29
   observations, all within the past 200 days).
3. The sparse moving average is the simple average of those 29 closes.
4. If the current close is above the sparse moving average, the target weight
   in BTC-USD is +1.0. Otherwise the target weight is 0 (cash, earning
   nothing).
5. No shorting and no leverage. Trades execute at the next session's close
   under the engine's standard timing.
6. Expected to be out of the market roughly 30-40% of the time.
7. Needs 197 days of history before the first signal; before that, hold cash.

Implementation notes
* The sampled closes are close[-1 - 7*k] for k = 0..28, so the oldest is 196
  days before the decision date and 197 rows are needed.
* If fewer than 197 rows are available, or any sampled close is missing or
  non-positive, the target is cash (weight 0).
* The target weight is returned on every decision. A 100% position in a
  single asset stays at 100% of NAV as the price moves, so re-sending +1.0
  while already invested does not create a trade.
* "Above" is strict: a close equal to the average means cash.
* lookback = 200 days covers the 197 rows required.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "BTC-USD"
STEP = 7
N_OBS = 29
REQUIRED_ROWS = STEP * (N_OBS - 1) + 1  # 197
WEIGHT_LONG = 1.0


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 200

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices[TICKER].to_numpy(dtype=float)
        if len(close) < REQUIRED_ROWS:
            return {TICKER: 0.0}
        sampled = close[::-1][: REQUIRED_ROWS : STEP]  # lags 0, 7, ..., 196
        if len(sampled) != N_OBS or not np.all(np.isfinite(sampled)) or np.any(sampled <= 0.0):
            return {TICKER: 0.0}
        sparse_ma = float(sampled.mean())
        current = float(close[-1])
        return {TICKER: WEIGHT_LONG if current > sparse_ma else 0.0}
