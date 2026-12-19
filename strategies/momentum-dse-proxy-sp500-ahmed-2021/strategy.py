"""Cross-sectional stock momentum (DSE momentum test, S&P 500 proxy).

Paper: Ahmed, F. (2021), "Assessment of Capital Market Efficiency in COVID-19",
European Journal of Business Management and Research 6(3).
doi:10.24018/ejbmr.2021.6.3.839

Rules (meta.json "rules"):
1. Rebalance on the last session of each month.
2. For each current S&P 500 member with enough history, compute the formation
   return as close at t-21 sessions divided by close at t-252 sessions, minus 1.
   This skips the most recent month.
3. Rank the stocks by formation return. Long the top 10% (decile) with equal
   weights summing to +0.5. Short the bottom 10% with equal weights summing to
   -0.5.
4. Gross exposure is 1.0 and net exposure is 0. Hold until the next month-end,
   then recompute and replace the whole book.
5. Skip stocks with missing prices over the lookback window.

Implementation notes
* Only columns of ``prices`` (the members on the decision date) are used.
* "Enough history" and "no missing prices" mean: all of the last 253 closes
  (t-252 through t) are present and positive. Other stocks are skipped.
* Close at t is row -1, so t-21 is row -22 and t-252 is row -253.
* Decile size = round(10% of eligible stocks), half rounded up, at least 1.
  If fewer than 2 stocks are eligible, the book is flat.
* Ties are broken deterministically by ticker (stable sort on ticker order).
* A fresh set of target weights is returned at every month-end (and at the
  engine's forced first decision, which is usually not a month-end).
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SKIP = 21
FORMATION = 252
DECILE = 0.10
SIDE_WEIGHT = 0.5


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        rows = FORMATION + 1
        if len(prices) < rows:
            return {}
        window = prices.iloc[-rows:]
        valid = window.notna().all() & (window > 0).all()
        eligible = window.loc[:, valid]
        n_stocks = eligible.shape[1]
        if n_stocks < 2:
            return {}

        formation = eligible.iloc[-(SKIP + 1)] / eligible.iloc[0] - 1.0
        formation = formation.sort_index().sort_values(ascending=False, kind="mergesort")

        n = max(1, int(math.floor(DECILE * n_stocks + 0.5)))
        n = min(n, n_stocks // 2)
        winners = list(formation.index[:n])
        losers = list(formation.index[-n:])

        out: dict[str, float] = {}
        for t in winners:
            out[str(t)] = SIDE_WEIGHT / n
        for t in losers:
            out[str(t)] = -SIDE_WEIGHT / n
        return out
