"""Total volatility long-short on S&P 500 members (China predictability proxy).

Paper: Cakici, N., Chan, K. and Topyan, K. (2015), "Cross-sectional stock
return predictability in China", European Journal of Finance.
doi:10.1080/1351847x.2014.997369

Rules (meta.json "rules"):
1. Decision date: last session of each month. Universe: the S&P 500 members
   on that date.
2. For each stock, compute total volatility as the standard deviation of daily
   simple returns over the last 126 sessions. Require at least 100 valid
   returns, otherwise exclude the stock.
3. Rank the eligible stocks by volatility. Long the lowest-volatility quintile
   in equal weight, totalling +0.5 of NAV. Short the highest-volatility
   quintile in equal weight, totalling -0.5 of NAV. Gross exposure is 1.0.
4. Hold until the next month-end rebalance. All other stocks have zero weight.

Implementation notes
* The columns of ``prices`` are the point-in-time members on the decision date.
* The window is the last 127 rows (126 daily returns). Returns are computed
  without filling gaps, so a missing price gives a missing return; non-finite
  returns count as invalid. Standard deviation uses pandas' default (ddof=1).
* From the extraction notes: with fewer than 50 eligible stocks the strategy
  holds cash, and the quintile size is floor(n / 5).
* Ties in volatility are broken by ticker so the result is deterministic.
* The engine's forced first decision is not a month-end; the same rule is
  applied there.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

VOL_WINDOW = 126
MIN_VALID_RETURNS = 100
MIN_ELIGIBLE = 50
QUANTILES = 5
LONG_TOTAL = 0.5
SHORT_TOTAL = 0.5


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 130

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        window = prices.iloc[-(VOL_WINDOW + 1):]
        returns = (window / window.shift(1) - 1.0).iloc[1:]
        returns = returns.replace([np.inf, -np.inf], np.nan)

        valid = returns.count()
        vol = returns.std()
        eligible = vol[(valid >= MIN_VALID_RETURNS) & np.isfinite(vol)]

        n = len(eligible)
        if n < MIN_ELIGIBLE:
            return {}
        k = int(math.floor(n / QUANTILES))
        if k <= 0:
            return {}

        ranked = (
            pd.DataFrame({"ticker": eligible.index.astype(str), "vol": eligible.to_numpy()})
            .sort_values(["vol", "ticker"], kind="mergesort")
        )
        tickers = list(ranked["ticker"])
        longs = tickers[:k]
        shorts = tickers[-k:]

        out: dict[str, float] = {}
        for t in longs:
            out[t] = float(LONG_TOTAL / k)
        for t in shorts:
            out[t] = float(-SHORT_TOTAL / k)
        return out
