"""MAX effect long-short on S&P 500 stocks.

Paper: Nartea, G. V., Wu, J. G. and Liu, H. T. (2014), "Extreme returns in
emerging stock markets: evidence of a MAX effect in South Korea", Applied
Financial Economics. doi:10.1080/09603107.2014.884696

Rules (meta.json "rules"):
1. At each month-end decision date, take the current S&P 500 members that have
   complete daily closes over the last 21 sessions.
2. For each stock compute daily simple returns over the last 21 sessions (about
   one month) and set MAX = the largest single daily return in that window.
3. Rank stocks by MAX. Long the lowest-MAX decile (10% of stocks), equal
   weighted, total long weight 1.0. Short the highest-MAX decile, equal
   weighted, total short weight 1.0.
4. Hold until the next month-end, then recompute and fully rebalance. Gross
   exposure is 2.0, net zero.

Implementation notes
* The 21 daily returns come from the last 22 closes. A stock is used only if
  all 22 closes are present (no NaN) and all 21 returns are finite, as in the
  extraction notes ("drop stocks with NaNs").
* Decile size k = floor(n / 10), at least 1, where n is the number of eligible
  stocks. Fewer than 2 eligible stocks: hold nothing.
* Ties in MAX are broken deterministically by ticker: stocks are sorted by
  ticker, then stably by MAX; the long leg takes the first k, the short leg the
  last k.
* The engine's forced first decision is not a month-end; the same rule is
  applied to the latest 22 closes there.
* lookback = 30 sessions comfortably contains the 22 closes needed.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 21          # daily returns in the MAX window
DECILE = 0.10
LONG_TOTAL = 1.0
SHORT_TOTAL = 1.0


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 30

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        window = prices.iloc[-(WINDOW + 1):]
        if len(window) < WINDOW + 1:
            return {}
        window = window.loc[:, window.notna().all()]
        rets = window.pct_change().iloc[1:]
        rets = rets.loc[:, np.isfinite(rets.to_numpy()).all(axis=0)]
        if rets.shape[1] < 2:
            return {}

        max_ret = rets.max().sort_index().sort_values(kind="mergesort")
        n = len(max_ret)
        k = max(1, n // 10)
        longs = list(max_ret.index[:k])
        shorts = list(max_ret.index[-k:])

        out: dict[str, float] = {}
        for t in longs:
            out[str(t)] = float(LONG_TOTAL / k)
        for t in shorts:
            out[str(t)] = float(-SHORT_TOTAL / k)
        return out
