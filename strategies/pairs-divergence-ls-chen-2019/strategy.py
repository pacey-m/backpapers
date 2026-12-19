"""Equity pairs trading: divergence from correlated peers (long-short).

Paper: Chen, H., Chen, S., Chen, Z. and Li, F. (2019), "Empirical Investigation
of an Equity Pairs Trading Strategy", Management Science 65(1).
doi:10.1287/mnsc.2017.2825

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date (last session of each
   month). Only stocks with a full close history over the correlation window
   are eligible.
2. Compute daily simple returns over the last 480 sessions up to and including
   the decision date. For each eligible stock i, compute the Pearson
   correlation of its daily returns with every other eligible stock, and take
   the 50 stocks with the highest correlation as its peers.
3. Ret_i is stock i's return from the previous month-end close to the current
   month-end close (about 21 sessions back). Cret_i is the equal-weighted
   average of the same one-month return across its 50 peers.
4. Divergence_i = Cret_i - Ret_i (the paper's beta scaling is dropped, i.e.
   beta = 1).
5. Rank stocks by divergence. Go long the top decile (largest divergence) with
   equal weights summing to +1.0. Go short the bottom decile with equal weights
   summing to -1.0. All other stocks get weight 0.
6. Rebalance monthly at month-end. Trades execute at the next session's close,
   as in the engine. Fully replace the portfolio each month. Gross exposure is
   2 and net exposure is about 0.

Implementation notes
* lookback = 481 prices give the 480 daily returns. A stock is eligible only if
  it has a positive, non-NaN close on every row of the window.
* Month-end closes are the last close of each calendar month in the window;
  Ret_i compares the latest (decision-date) close with the previous calendar
  month's last close. At the engine's forced first decision (not a month-end)
  the latest close stands in for the current month-end.
* Self-correlation is excluded when picking peers; NaN correlations (a stock
  with zero return variance) rank last. Ties in peer selection and in the
  divergence ranking are broken by ticker (alphabetical order).
* Decile size = max(1, n // 10). With fewer than 100 eligible stocks the
  strategy holds nothing.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

CORR_WINDOW = 480
N_PEERS = 50
MIN_ELIGIBLE = 100


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = CORR_WINDOW + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        window = prices.iloc[-(CORR_WINDOW + 1):]
        if len(window) < CORR_WINDOW + 1:
            return {}
        ok = window.notna().all() & (window > 0).all()
        tickers = sorted(str(c) for c in window.columns[ok.to_numpy()])
        n = len(tickers)
        if n < MIN_ELIGIBLE:
            return {}
        px = window.loc[:, tickers]

        # Peers: 50 highest daily-return correlations, self excluded.
        rets = px.pct_change().iloc[1:].to_numpy(dtype=float)
        with np.errstate(invalid="ignore", divide="ignore"):
            corr = np.corrcoef(rets, rowvar=False)
        corr = np.where(np.isfinite(corr), corr, -np.inf)
        np.fill_diagonal(corr, -np.inf)
        peers = np.argsort(-corr, axis=1, kind="stable")[:, :N_PEERS]

        # One-month return: previous month-end close to current close.
        month_end = px.groupby(px.index.to_period("M")).last()
        if len(month_end) < 2:
            return {}
        ret = (month_end.iloc[-1] / month_end.iloc[-2] - 1.0).to_numpy(dtype=float)
        cret = ret[peers].mean(axis=1)
        divergence = cret - ret
        if not np.all(np.isfinite(divergence)):
            return {}

        k = max(1, n // 10)
        order = np.argsort(-divergence, kind="stable")
        longs = order[:k]
        shorts = order[-k:]
        out: dict[str, float] = {}
        for i in longs:
            out[tickers[i]] = 1.0 / k
        for i in shorts:
            out[tickers[i]] = -1.0 / k
        return out
