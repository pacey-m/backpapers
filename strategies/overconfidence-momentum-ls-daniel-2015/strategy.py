"""Overconfidence-driven momentum long-short on S&P 500 stocks.

Paper: Daniel, K. and Hirshleifer, D. A. (2015), "Overconfident Investors,
Predictable Returns, and Excessive Trading", Journal of Economic Perspectives
29(4), 61-88. doi:10.1257/jep.29.4.61

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date (point in time).
2. At each month-end, compute each stock's return from the close 252 sessions
   ago to the close 21 sessions ago (12-1 momentum). Skip stocks lacking this
   history.
3. Rank stocks by this return. Go long the top decile and short the bottom
   decile, using equal weights within each leg.
4. Long leg totals +100% of NAV and short leg totals -100%, so gross exposure
   is 200%.
5. Rebalance monthly to these target weights; there is no cash holding beyond
   what the weights imply.

Implementation notes
* "The close 21 sessions ago" is row -22 of the window and "the close 252
  sessions ago" is row -253 (the decision date's close is row -1).
* Stocks with a NaN (or non-positive) price at either row, or a non-finite
  return, are skipped.
* Decile size k = floor(n / 10), at least 1, where n is the number of stocks
  with a valid momentum return.
* Ties are broken deterministically by ticker: stocks are sorted by ticker
  first and then by return with a stable sort, so among equal returns the
  alphabetically earlier ticker ranks higher.
* The engine's forced first decision is not a month-end; the same rule is
  applied on whatever date it is called.
* lookback = 260 sessions, enough for the 253 rows needed.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_AGO = 253   # row offset from the end: close 252 sessions ago
SKIP = 22        # row offset from the end: close 21 sessions ago
DECILE = 10
LEG_GROSS = 1.0


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < LONG_AGO:
            return {}
        start = prices.iloc[-LONG_AGO]
        end = prices.iloc[-SKIP]
        valid = start.notna() & end.notna() & (start > 0) & (end > 0)
        mom = (end[valid] / start[valid] - 1.0).astype(float)
        mom = mom[np.isfinite(mom.to_numpy())]
        n = len(mom)
        if n < 2:
            return {}
        k = max(n // DECILE, 1)
        ranked = mom.sort_index().sort_values(ascending=False, kind="mergesort")
        longs = ranked.index[:k]
        shorts = ranked.index[-k:]
        w = LEG_GROSS / k
        out: dict[str, float] = {str(t): float(w) for t in longs}
        out.update({str(t): float(-w) for t in shorts})
        return out
