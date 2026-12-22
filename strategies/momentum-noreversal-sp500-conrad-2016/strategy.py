"""Persistent momentum without reversal, S&P 500 long-short.

Paper: Conrad, J. S. and Yavuz, M. D. (2016), "Momentum and Reversal: Does
What Goes Up Always Come Down?", Review of Finance (listed in meta as
European Finance Review). doi:10.1093/rof/rfw006

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date (point-in-time).
2. At each month-end, compute each stock's 12-1 momentum as
   close[t-21 sessions] / close[t-252 sessions] - 1. This skips the most
   recent month.
3. Drop stocks with missing prices in that window.
4. Rank the remaining stocks by this return. Go long the top decile, equal
   weighted, with total long weight 0.5.
5. Go short the bottom decile, equal weighted, with total short weight 0.5.
   Gross exposure is 1.0 and the portfolio is dollar neutral.
6. Hold until the next month-end rebalance.

Implementation notes
* t is the last row of ``prices`` (the decision date), so close[t-21] is row
  -22 and close[t-252] is row -253; lookback = 260 covers it.
* "Missing prices in that window" is read as in the extraction notes: a stock
  is dropped if its close is NaN (or not positive) at either t-21 or t-252.
* Each leg holds floor(n/10) stocks (at least 1), where n is the number of
  valid stocks. With fewer than 50 valid stocks, or too little history, the
  strategy holds nothing (returns all-zero weights).
* Ties are broken deterministically by ticker (alphabetical, stable sort).
* The engine's forced first decision is not a month-end; the same rule is
  applied there using the latest close as t.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SKIP = 21          # sessions skipped at the recent end
FORMATION = 252    # sessions back to the start of the formation window
DECILE = 10
LEG_WEIGHT = 0.5
MIN_STOCKS = 50


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < FORMATION + 1:
            return {}
        recent = prices.iloc[-1 - SKIP]
        start = prices.iloc[-1 - FORMATION]
        valid = recent.notna() & start.notna() & (recent > 0) & (start > 0)
        mom = (recent[valid] / start[valid] - 1.0).astype(float)
        n = len(mom)
        if n < MIN_STOCKS:
            return {}
        k = max(n // DECILE, 1)

        mom = mom.sort_index()
        winners = mom.sort_values(ascending=False, kind="mergesort").index[:k]
        losers = mom.sort_values(ascending=True, kind="mergesort").index[:k]

        w_long = LEG_WEIGHT / k
        w_short = -LEG_WEIGHT / k
        out: dict[str, float] = {str(t): float(w_long) for t in winners}
        for t in losers:
            out[str(t)] = float(w_short)
        return out
