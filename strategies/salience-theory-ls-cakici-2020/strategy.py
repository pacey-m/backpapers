"""Salience theory long-short on S&P 500 stocks.

Paper: Cakici, N. and Zaremba, A. (2021), "Salience Theory and the Cross-Section
of Stock Returns: International and Further Evidence", Journal of Financial
Economics. doi:10.1016/j.jfineco.2021.10.010

Rules (meta.json "rules"):
1. Universe: the S&P 500 members on each decision date, using adjusted daily
   closes.
2. At each month-end, build 13 month-end closes by taking the close every 21
   sessions backwards from the decision date, and compute 12 monthly returns
   per stock. Drop stocks with missing data.
3. For each of the 12 months, compute the cross-sectional equal-weighted
   average return of the eligible stocks, r_bar.
4. Salience of stock i in month t: s = |r - r_bar| / (|r| + |r_bar| + 0.1).
5. Rank the 12 salience values within each stock, with rank 1 for the most
   salient. Weight w_k = 0.7^k, divided by the average of the 12 weights so
   that the weights average 1.
6. ST_i = sample covariance over the 12 months between w and r for stock i.
7. Sort stocks by ST into quintiles. Go long the lowest-ST quintile with equal
   weights summing to +1.0, and short the highest-ST quintile with equal
   weights summing to -1.0. Gross exposure is 2.
8. Rebalance monthly, with no skip month. Hold the positions until the next
   month-end.

Implementation notes
* The 13 closes are rows -1, -22, ..., -253 of the window (lookback 260).
  "Missing data" means a NaN (or non-positive) close at any of these 13 rows;
  such stocks are dropped before r_bar is computed.
* Salience ties within a stock are ranked in chronological order (stable sort).
* The covariance uses ddof=1 (sample covariance).
* Quintile size is floor(N / 5) stocks per side. ST ties are broken by ticker.
* At least 100 eligible stocks are required; otherwise (or if the window is
  too short) the portfolio is flat.
* The engine's forced first decision is not a month-end; the latest close
  stands in for the month-end close there.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

STEP = 21
N_MONTHS = 12
DELTA = 0.7
THETA = 0.1
N_QUANTILES = 5
MIN_STOCKS = 100


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        n_rows = len(prices)
        if n_rows < STEP * N_MONTHS + 1:
            return {}
        rows = [n_rows - 1 - STEP * j for j in range(N_MONTHS, -1, -1)]
        closes = prices.iloc[rows]
        valid = closes.notna().all() & (closes > 0).all()
        closes = closes.loc[:, valid]
        if closes.shape[1] < MIN_STOCKS:
            return {}

        c = closes.to_numpy(dtype=float)
        r = c[1:] / c[:-1] - 1.0                      # 12 x N monthly returns
        r_bar = r.mean(axis=1, keepdims=True)         # cross-sectional mean
        s = np.abs(r - r_bar) / (np.abs(r) + np.abs(r_bar) + THETA)

        order = np.argsort(-s, axis=0, kind="stable")
        ranks = np.argsort(order, axis=0, kind="stable") + 1   # 1 = most salient
        w = DELTA ** ranks.astype(float)
        w = w / w.mean(axis=0, keepdims=True)

        cov = ((w - w.mean(axis=0)) * (r - r.mean(axis=0))).sum(axis=0) / (N_MONTHS - 1)
        st = pd.Series(cov, index=closes.columns)
        st = st[np.isfinite(st)]
        if len(st) < MIN_STOCKS:
            return {}

        st = st.sort_index().sort_values(kind="stable")
        q = len(st) // N_QUANTILES
        if q < 1:
            return {}
        longs = st.index[:q]
        shorts = st.index[-q:]
        out: dict[str, float] = {}
        for t in longs:
            out[str(t)] = 1.0 / q
        for t in shorts:
            out[str(t)] = -1.0 / q
        return out
