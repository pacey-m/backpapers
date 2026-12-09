"""Betting Against Lottery Stocks (MAX5) on the S&P 500.

Paper: Rakhyani, S. and Sehgal, S. (2026), "How Do Beta and Other Risk-Based
Portfolio Strategies Perform in Major Asian Markets?", International Journal of
Finance & Economics. doi:10.1002/ijfe.70329

Rules (meta.json "rules"):
1. On the last session of each month, take the stocks that are S&P 500 members
   on that date.
2. For each member, compute simple daily close-to-close returns over the last
   21 sessions, up to and including the decision date.
3. MAX5 is the average of the 5 highest of those 21 daily returns.
4. Skip any stock that is missing a price in the 22-session window (21 returns
   need 22 closes).
5. Rank the eligible stocks by MAX5 and split them into quintiles.
6. Go long the lowest-MAX5 quintile with equal weights summing to +1.0 (each
   stock gets +1/N_low).
7. Go short the highest-MAX5 quintile with equal weights summing to -1.0 (each
   stock gets -1/N_high).
8. The book is dollar-neutral, with gross exposure 2.0. All other stocks get
   weight 0.
9. Hold the positions until the next month-end rebalance.

Implementation notes
* The columns of ``prices`` are the point-in-time S&P 500 members on the
  decision date (there are no extra tickers in the universe).
* The window is the last 22 closes (the decision date's close included). A
  stock with any NaN or a non-positive close in that window is skipped.
* Quintiles: with n eligible stocks, the long leg is the floor(n/5) lowest
  MAX5 and the short leg the floor(n/5) highest, so both legs have the same
  size. Ties are broken by ticker: stocks are sorted by ticker first and then
  stable-sorted by MAX5, so among equal MAX5 the alphabetically earlier ticker
  ranks lower.
* The engine's forced first decision (two sessions before the report start) is
  not a month-end; the same rule is applied on that date.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW_RETURNS = 21
WINDOW_CLOSES = WINDOW_RETURNS + 1
TOP_K = 5
N_QUANTILES = 5
LEG_GROSS = 1.0


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 30

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < WINDOW_CLOSES:
            return {}
        window = prices.iloc[-WINDOW_CLOSES:]
        complete = window.notna().all() & (window > 0).all()
        window = window.loc[:, complete]
        if window.shape[1] == 0:
            return {}

        rets = window.to_numpy(dtype=float)
        rets = rets[1:] / rets[:-1] - 1.0
        max5 = np.sort(rets, axis=0)[-TOP_K:].mean(axis=0)
        signal = pd.Series(max5, index=window.columns)
        signal = signal[np.isfinite(signal.to_numpy())]

        n_leg = len(signal) // N_QUANTILES
        if n_leg == 0:
            return {}

        ranked = signal.sort_index().sort_values(kind="mergesort")
        longs = list(ranked.index[:n_leg])
        shorts = list(ranked.index[-n_leg:])

        out: dict[str, float] = {t: LEG_GROSS / n_leg for t in longs}
        for t in shorts:
            out[t] = -LEG_GROSS / n_leg
        return {str(t): float(w) for t, w in out.items()}
