"""S&P 500 long-term reversal decile long-short (price-based value proxy).

Paper: Pätäri, E. J. and Leivo, T. H. (2015), "A Closer Look at Value Premium:
Literature Review and Synthesis", Journal of Economic Surveys.
doi:10.1111/joes.12133

Rules (meta.json "rules"):
1. Decision date: the last session of each month. The universe is the S&P 500
   members on that date.
2. For each stock with at least 480 sessions of valid closing prices, compute
   signal = close[t-21] / close[t-480] - 1, where t is the decision session.
   This is the return over roughly the past 2 years, skipping the most recent
   21 sessions.
3. Drop stocks with missing data in that window. Rank the remaining stocks by
   signal.
4. Long the bottom 10% of stocks (lowest signal, the 'value' proxy), equal
   weighted, with total long weight +0.5.
5. Short the top 10% of stocks (highest signal, the 'growth' proxy), equal
   weighted, with total short weight -0.5.
6. Gross exposure is 1 and net exposure is 0. All other weights are 0.
   Rebalance fully each month-end.

Implementation notes
* lookback = 481 rows, so the window runs from close[t-480] (row -481) to the
  decision close (row -1); close[t-21] is row -22.
* "Missing data in that window" is read as: a stock is eligible only if every
  close in the 481-row window is valid (no NaN). This also satisfies the
  "at least 480 sessions of valid closes" requirement. Stocks with a
  non-positive start price or a non-finite signal are dropped as well.
* Decile size is max(1, floor(0.1 * N)) for N eligible stocks; weights are
  +0.5/n on the long leg and -0.5/n on the short leg.
* Ties in the signal are broken deterministically by ticker (alphabetical).
* The engine's forced first decision is not a month-end; the same rule is
  applied there using the latest close as t.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION = 480     # close[t-480]
SKIP = 21           # close[t-21]
DECILE = 0.10
LEG_WEIGHT = 0.5


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = FORMATION + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < FORMATION + 1:
            return {}
        window = prices.iloc[-(FORMATION + 1):]
        valid = window.notna().all(axis=0)
        start = window.iloc[0]
        end = window.iloc[-(SKIP + 1)]
        ok = valid & (start > 0)
        signal = (end[ok] / start[ok] - 1.0).astype(float)
        signal = signal[np.isfinite(signal.to_numpy())]

        n = len(signal)
        if n < 2:
            return {}
        k = max(1, int(math.floor(DECILE * n)))

        ranked = pd.DataFrame({"ticker": signal.index.astype(str), "signal": signal.to_numpy()})
        ranked = ranked.sort_values(["signal", "ticker"], kind="mergesort")
        longs = list(ranked["ticker"].iloc[:k])
        shorts = list(ranked["ticker"].iloc[-k:])

        out: dict[str, float] = {}
        for t in longs:
            out[t] = LEG_WEIGHT / k
        for t in shorts:
            out[t] = -LEG_WEIGHT / k
        return out
