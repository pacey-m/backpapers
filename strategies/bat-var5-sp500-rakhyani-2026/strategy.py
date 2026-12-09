"""Betting against left-tail risk (5% VaR) in S&P 500 stocks.

Paper: Rakhyani, S. and Sehgal, S. (2026), "How Do Beta and Other Risk-Based
Portfolio Strategies Perform in Major Asian Markets?", International Journal
of Finance & Economics. doi:10.1002/ijfe.70329

Rules (meta.json "rules"):
1. Rebalance on the last NYSE session of each month, using that day's
   point-in-time S&P 500 members.
2. For each member, compute simple daily returns from adjusted closes over the
   last 252 sessions up to and including the rebalance date.
3. Keep only stocks with at least 200 valid daily returns in that window.
4. Left-tail risk = minus the 5th percentile of those daily returns (the 5%
   historical value-at-risk, expressed as a positive loss). Compute the
   percentile with linear interpolation, numpy's default.
5. Rank the eligible stocks by left-tail risk and split them into quintiles.
6. Long the quintile with the lowest left-tail risk with total weight +1.0,
   split equally across its stocks.
7. Short the quintile with the highest left-tail risk with total weight -1.0,
   split equally across its stocks.
8. Gross exposure is 2.0 and net exposure is zero. All other members get
   weight 0.
9. Hold the positions until the next month-end rebalance.

Implementation notes
* lookback = 253 closes, giving up to 252 simple daily returns
  (close / previous close - 1, no forward filling). Returns that are NaN or
  infinite (missing or non-positive prices) are not valid and are dropped per
  stock before taking the percentile.
* The 5th percentile is np.nanpercentile(r, 5), which equals np.percentile on
  the stock's valid returns (linear interpolation).
* Quintile size n = floor(N / 5), at least 1, where N is the number of eligible
  stocks. The long leg is the n stocks with the smallest left-tail risk, the
  short leg the n stocks with the largest; ties are broken by ticker
  (alphabetical) for determinism.
* If fewer than 10 stocks are eligible, the strategy holds nothing.
* The engine's forced first decision (not a month-end) uses the same rule on
  that day's members.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW_RETURNS = 252
MIN_RETURNS = 200
VAR_PERCENTILE = 5.0
N_QUANTILES = 5
MIN_ELIGIBLE = 10
LEG_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = WINDOW_RETURNS + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        closes = prices.iloc[-(WINDOW_RETURNS + 1):].astype(float)
        returns = (closes / closes.shift(1) - 1.0).iloc[1:]
        returns = returns.replace([np.inf, -np.inf], np.nan)

        valid_counts = returns.notna().sum()
        eligible = valid_counts[valid_counts >= MIN_RETURNS].index
        if len(eligible) < MIN_ELIGIBLE:
            return {}

        arr = returns[eligible].to_numpy(dtype=float)
        tail_risk = -np.nanpercentile(arr, VAR_PERCENTILE, axis=0)
        table = pd.DataFrame({"ticker": [str(t) for t in eligible], "risk": tail_risk})
        table = table[np.isfinite(table["risk"])]
        if len(table) < MIN_ELIGIBLE:
            return {}

        n = max(len(table) // N_QUANTILES, 1)
        longs = table.sort_values(["risk", "ticker"], ascending=[True, True])["ticker"].iloc[:n]
        shorts = table.sort_values(["risk", "ticker"], ascending=[False, True])["ticker"].iloc[:n]

        out: dict[str, float] = {}
        for t in longs:
            out[t] = LEG_WEIGHT / n
        for t in shorts:
            out[t] = -LEG_WEIGHT / n
        return out
