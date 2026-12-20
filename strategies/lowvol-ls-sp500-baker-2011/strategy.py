"""Low-volatility minus high-volatility long-short on S&P 500 stocks.

Paper: Baker, M. P., Bradley, B. O. and Wurgler, J. A. (2011), "Benchmarks as
Limits to Arbitrage: Understanding the Low-Volatility Anomaly", Financial
Analysts Journal 67(1), 40-54. doi:10.2469/faj.v67.n1.4

Rules (meta.json "rules"):
1. Universe: the S&P 500 members on each decision date (point-in-time).
   Decisions are made at the last session of each month.
2. For each member with a complete 252-session history of adjusted closes,
   compute the standard deviation of its daily simple returns over the last
   252 sessions. Drop stocks with missing data in that window.
3. Rank the stocks by this volatility and form quintiles. The low-volatility
   quintile is the lowest 20% and the high-volatility quintile is the highest 20%.
4. Weights: each stock in the low-volatility quintile gets +0.5/N_low and each
   stock in the high-volatility quintile gets -0.5/N_high. Gross exposure is
   1.0, with 0.5 long and 0.5 short, and net exposure is zero.
5. All other stocks get weight 0. Hold until the next month-end rebalance,
   where all weights are recomputed.

Implementation notes
* The window is the last 253 closes ending on the decision date, giving 252
  daily simple returns. Rule 2 asks for a *complete* history, so a stock with
  any missing close in that window is dropped (the extraction notes suggested
  tolerating ~240 valid returns; the stricter rule text is followed instead).
  A stock whose volatility is not finite (e.g. a zero price) is also dropped.
* Volatility is the sample standard deviation (ddof=1, the pandas default).
* Quintile size k = floor(n/5), minimum 1, where n is the number of eligible
  stocks. Ties in volatility are broken by ticker (alphabetical) through a
  stable sort, so the selection is deterministic.
* Weights are returned only for today's columns of ``prices`` (current
  members); stocks that left the index are sold by the engine.
* The engine's forced first decision is not a month-end; the same rule is
  applied there using the latest close.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 252          # daily returns in the volatility window
QUINTILE = 5
LONG_GROSS = 0.5
SHORT_GROSS = 0.5


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < WINDOW + 1:
            return {}
        window = prices.iloc[-(WINDOW + 1):]
        complete = window.columns[window.notna().all().to_numpy()]
        if len(complete) == 0:
            return {}
        rets = window[complete].pct_change().iloc[1:]
        vol = rets.std()
        vol = vol[np.isfinite(vol.to_numpy(dtype=float))]
        n = len(vol)
        if n < 2:
            return {}

        # Stable sorts: by ticker first, then by volatility, so ties go by ticker.
        ranked = vol.sort_index(kind="mergesort").sort_values(kind="mergesort")
        k = max(1, math.floor(n / QUINTILE))
        low = ranked.index[:k]
        high = ranked.index[-k:]

        out: dict[str, float] = {}
        for t in low:
            out[str(t)] = LONG_GROSS / len(low)
        for t in high:
            out[str(t)] = -SHORT_GROSS / len(high)
        return out
