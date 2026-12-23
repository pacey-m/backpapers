"""Sorted-returns momentum long-short on S&P 500 stocks (JSE anomaly study).

Paper: Hoffman, A. J. (2012), "Stock return anomalies: Evidence from the
Johannesburg Stock Exchange", Investment Analysts Journal.
doi:10.1080/10293523.2012.11082542

Rules (meta.json "rules"):
1. At each month-end, take the S&P 500 members on that date that have at least
   253 sessions of adjusted closing prices.
2. Compute each stock's momentum as close(t-21 sessions) / close(t-252 sessions)
   - 1, which is the roughly 12-month return skipping the most recent month.
3. Rank stocks by momentum and form quintiles. Go long the top quintile and
   short the bottom quintile.
4. Weights are equal within each leg: +0.5/N_long per long stock and
   -0.5/N_short per short stock, so gross exposure is 1.0 and net exposure is 0.
5. Rebalance at every month-end and hold until the next one. Stocks with
   missing data are excluded.

Implementation notes
* Offsets are relative to the decision date's last row: close(t-21) is row -22
  and close(t-252) is row -253 of the window.
* "At least 253 sessions" is read as: all of the last 253 rows of the window
  are priced (no NaN). Stocks with a NaN in either price, a non-positive
  starting price or a non-finite momentum are dropped.
* If fewer than 50 stocks are eligible, no positions are held (empty dict).
* Quintile size is floor(N / 5). Ties in momentum are broken by ticker
  (ascending), so the result is deterministic.
* The engine's forced first decision (not a month-end) applies the same rule.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SKIP = 21
FORMATION = 252
MIN_HISTORY = 253
MIN_STOCKS = 50
N_QUANTILES = 5
LEG_GROSS = 0.5


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < MIN_HISTORY:
            return {}
        window = prices.iloc[-MIN_HISTORY:]
        full_history = window.notna().all(axis=0)

        recent = prices.iloc[-(SKIP + 1)]
        start = prices.iloc[-(FORMATION + 1)]
        momentum = recent / start - 1.0

        valid = full_history & recent.notna() & start.notna() & (start > 0.0)
        momentum = momentum[valid]
        momentum = momentum[np.isfinite(momentum.to_numpy(dtype=float))]

        n = len(momentum)
        if n < MIN_STOCKS:
            return {}
        q = n // N_QUANTILES
        if q == 0:
            return {}

        frame = pd.DataFrame({"ticker": momentum.index.astype(str),
                              "mom": momentum.to_numpy(dtype=float)})
        ordered = frame.sort_values(["mom", "ticker"], ascending=[True, True], kind="mergesort")
        shorts = list(ordered["ticker"].iloc[:q])
        longs = list(ordered["ticker"].iloc[-q:])

        out: dict[str, float] = {}
        for t in longs:
            out[t] = LEG_GROSS / len(longs)
        for t in shorts:
            out[t] = -LEG_GROSS / len(shorts)
        return out
