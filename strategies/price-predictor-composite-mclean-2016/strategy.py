"""Composite of price-based published stock predictors (long-short S&P 500).

Paper: McLean, R. D. and Pontiff, J. (2016), "Does Academic Research Destroy
Stock Return Predictability?", Journal of Finance 71(1), 5-32.
doi:10.1111/jofi.12365

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date (point-in-time), using
   adjusted daily closes.
2. Rebalance on the last session of each month. Drop any stock with fewer than
   253 sessions of history.
3. Compute five signals per stock. (1) Momentum: close[t-21]/close[t-252]-1,
   which skips the latest month. (2) Short-term reversal: minus the 21-session
   return. (3) 52-week-high proximity: close[t] divided by the maximum close
   over the last 252 sessions. (4) Low volatility: minus the standard deviation
   of daily returns over the last 126 sessions. (5) Low max-return: minus the
   largest daily return over the last 21 sessions.
4. For each signal, convert values to cross-sectional percentile ranks from 0
   to 1, where a higher rank means a more attractive stock. Composite score =
   simple average of the five ranks.
5. Go long the top 20% of stocks by composite score at equal weight, summing to
   +1.0. Go short the bottom 20% at equal weight, summing to -1.0. Gross
   exposure is 2 and no cash is used.
6. Hold until the next month-end rebalance.

Implementation notes
* "253 sessions of history" = a price on each of the last 253 rows of the
  window (t and the 252 sessions before it), which is exactly what the
  momentum signal needs.
* The "last 252 sessions" for the 52-week high include t itself. Volatility is
  the sample standard deviation (ddof=1) of the last 126 daily returns.
* Percentile ranks use pandas rank(pct=True) (average method for ties), with
  NaN signals dropped; a stock with any non-finite signal is excluded.
* Quintile size k = floor(0.2 * N), at least 1, with N the number of eligible
  stocks; fewer than 2 eligible stocks means no position. Ties in the composite
  are broken by ticker so the result is deterministic.
* The engine's forced first decision is not a month-end; the latest close is
  used as the decision close there.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

HISTORY = 253        # t and the 252 sessions before it
SKIP = 21            # momentum skips the latest month
HIGH_WINDOW = 252
VOL_WINDOW = 126
MAX_WINDOW = 21
QUINTILE = 0.20


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < HISTORY:
            return {}
        window = prices.iloc[-HISTORY:]
        eligible = window.columns[window.notna().all()]
        p = window[eligible].astype(float)
        if p.shape[1] < 2:
            return {}

        rets = p.pct_change()
        signals = pd.DataFrame({
            "mom": p.iloc[-1 - SKIP] / p.iloc[-HISTORY] - 1.0,
            "rev": -(p.iloc[-1] / p.iloc[-1 - SKIP] - 1.0),
            "high": p.iloc[-1] / p.iloc[-HIGH_WINDOW:].max(),
            "vol": -rets.iloc[-VOL_WINDOW:].std(),
            "maxret": -rets.iloc[-MAX_WINDOW:].max(),
        })
        signals = signals.replace([np.inf, -np.inf], np.nan)

        ranks = signals.rank(pct=True)
        score = ranks.mean(axis=1, skipna=False).dropna()
        n = len(score)
        if n < 2:
            return {}

        k = max(1, int(math.floor(QUINTILE * n)))
        table = pd.DataFrame({"score": score.to_numpy(), "ticker": score.index.astype(str)})
        table = table.sort_values(["score", "ticker"], ascending=[False, True])
        longs = list(table["ticker"].iloc[:k])
        shorts = list(table["ticker"].iloc[-k:])

        w = 1.0 / k
        out: dict[str, float] = {t: w for t in longs}
        for t in shorts:
            out[t] = -w
        return out
