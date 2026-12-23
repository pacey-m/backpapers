"""December penalty on year-to-date winners (long-short).

Paper: Andreu, L., Ortiz, C. and Sarto, J. L. (2013), "Seasonal Anomalies in
Pension Plans", Journal of Behavioral Finance. doi:10.1080/15427560.2013.849705

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date. Rebalance monthly on the
   last session of each month.
2. On the last session of November, compute each stock's return from the last
   close of the previous year (the last session of December) to that day. If
   that close is not in the window, use the close 230 sessions earlier. Drop
   stocks with missing prices.
3. Rank stocks by this return. Go long the bottom decile in equal weight
   (total +0.5) and short the top decile in equal weight (total -0.5). The
   gross exposure is 1.
4. Hold through December. On the last session of December, set all weights
   to zero.
5. On every other month-end, hold zero weights (all cash). The strategy is
   expected to be flat 11 months of the year.

Implementation notes
* The book is formed only when the decision date is the last session of
  November (ctx.is_month_end and month == 11). Every other decision returns
  {} (all weights zero), which closes the December book at the December
  month-end and keeps the strategy flat otherwise.
* The engine's forced first decision (two sessions before 2018-01-01) is not
  a November month-end, so it returns zero weights; the first book is formed
  at the end of November 2018.
* "Last close of the previous year" is the last row of the window dated in
  the previous calendar year. lookback = 260 sessions always contains it at a
  November month-end; the 230-sessions-back fallback is kept as the rule says.
* A stock is dropped if its base close or its current close is missing or
  non-positive. Decile size is floor(N / 10), at least 1. Ties in the return
  are broken by ticker (alphabetical order) with a stable sort.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION_MONTH = 11
FALLBACK_SESSIONS = 230
DECILE = 10
SIDE_WEIGHT = 0.5


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if not (ctx.is_month_end and ctx.date.month == FORMATION_MONTH):
            return {}

        prev_year = np.asarray(prices.index.year == ctx.date.year - 1)
        if prev_year.any():
            base = prices.loc[prev_year].iloc[-1]
        elif len(prices) > FALLBACK_SESSIONS:
            base = prices.iloc[-1 - FALLBACK_SESSIONS]
        else:
            return {}

        close = prices.iloc[-1]
        valid = base.notna() & close.notna() & (base > 0) & (close > 0)
        ret = (close[valid] / base[valid] - 1.0).astype(float)
        ret = ret[np.isfinite(ret.to_numpy())]

        n = len(ret)
        k = max(n // DECILE, 1)
        if 2 * k > n:
            return {}

        ranked = ret.sort_index().sort_values(kind="mergesort")
        losers = ranked.index[:k]
        winners = ranked.index[-k:]

        out: dict[str, float] = {}
        for t in losers:
            out[str(t)] = SIDE_WEIGHT / k
        for t in winners:
            out[str(t)] = -SIDE_WEIGHT / k
        return out
