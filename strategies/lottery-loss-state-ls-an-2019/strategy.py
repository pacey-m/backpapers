"""Lottery anomaly among capital-loss stocks (MAX long-short).

Paper: An, L., Wang, H., Wang, J. and Yu, J. (2019), "Lottery-Related Anomalies:
The Role of Reference-Dependent Preferences", Management Science.
doi:10.1287/mnsc.2018.3205

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date (point-in-time), using
   adjusted daily closes.
2. Decide on the last session of each month. Use stocks with at least 250
   sessions of history.
3. Lottery measure MAX: the highest daily simple return over the last 21 sessions.
4. Loss-state proxy: a stock is in the loss state if its close is below the
   simple average of its last 250 daily closes. This stands in for a negative
   capital gains overhang.
5. Among loss-state stocks only, rank by MAX. If fewer than 50 stocks qualify,
   hold no positions (empty portfolio).
6. Long the lowest-MAX quintile with equal weights summing to +0.5. Short the
   highest-MAX quintile with equal weights summing to -0.5. All other stocks get
   weight 0.
7. Hold until the next month-end rebalance, when all positions are recomputed.

Implementation notes
* The window ends at and includes the decision date. "At least 250 sessions of
  history" is read as: all of the last 250 closes are present (no NaN); other
  stocks are dropped.
* The 250-session average includes the decision date's close.
* MAX uses the 21 daily returns computed from the last 22 closes.
* Quintile size is floor(n / 5) of the n loss-state stocks (at least 1). Ties in
  MAX are broken by ticker so the result is deterministic.
* Returning {} closes every position (empty portfolio).
* The engine's forced first decision is not a month-end; the same rules apply
  there using the latest close.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

HISTORY = 250
MAX_WINDOW = 21
MIN_STOCKS = 50
LEG_GROSS = 0.5


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < HISTORY:
            return {}
        window = prices.iloc[-HISTORY:]
        valid = window.columns[window.notna().all().to_numpy()]
        hist = window[valid]
        if hist.shape[1] == 0:
            return {}

        close = hist.iloc[-1]
        sma = hist.mean()
        rets = hist.iloc[-(MAX_WINDOW + 1):].pct_change().iloc[1:]
        mx = rets.max()

        loss = (close < sma) & pd.Series(np.isfinite(mx.to_numpy()), index=mx.index)
        cand = mx[loss]
        n = len(cand)
        if n < MIN_STOCKS:
            return {}

        ranked = pd.DataFrame(
            {"max": cand.to_numpy(dtype=float), "ticker": cand.index.astype(str)}
        ).sort_values(["max", "ticker"], kind="mergesort")
        q = max(n // 5, 1)
        longs = list(ranked["ticker"].iloc[:q])
        shorts = list(ranked["ticker"].iloc[-q:])

        out: dict[str, float] = {}
        for t in longs:
            out[t] = float(LEG_GROSS / q)
        for t in shorts:
            out[t] = float(-LEG_GROSS / q)
        return out
