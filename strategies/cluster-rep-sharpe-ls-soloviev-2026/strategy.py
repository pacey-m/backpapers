"""Correlation-cluster representatives by Sharpe (long-short).

Paper: Soloviev, V. P. and Kirsopp, J. (2026), "Large-Scale Streaming Portfolio
Optimization with Pauli Correlation Encoding", arXiv:2611.32769.

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date. Decide on the last session
   of each month, using the last 126 daily returns. Keep only stocks with a
   full 126-day return history in the window.
2. Compute the Pearson correlation matrix of daily returns over the 126-day
   window. Distance d = 1 - |rho|.
3. Cluster the stocks into k = 15 clusters with average-linkage agglomerative
   clustering on d, cut at 15 clusters. This replaces the paper's
   Pauli-correlation-encoded recursive graph cut, which also groups correlated
   assets.
4. For each stock compute the in-window Sharpe: mean daily return divided by
   the standard deviation of daily returns, times sqrt(252). Risk-free rate is
   zero.
5. Add a stickiness bonus of 0.025 to the score of any stock that was held long
   in the previous rebalance, and to the short-side score of any stock held
   short (applied as a bonus to its short ranking, i.e. a subtraction from its
   Sharpe for the short pick).
6. In each cluster with at least 2 stocks, pick the stock with the highest
   score as the long representative and the stock with the lowest score as the
   short representative. A cluster with fewer than 2 stocks is skipped.
7. Weights: the long picks are equal-weighted to a total of +1.0 and the short
   picks are equal-weighted to a total of -1.0, so gross exposure is 2.0 and
   net is about 0. Hold until the next month-end rebalance.

Implementation notes
* lookback = 127 sessions gives 126 daily returns. A stock is kept only if all
  127 closes in the window are present. Stocks whose returns have zero standard
  deviation (correlation and Sharpe undefined) are dropped as well.
* Clustering is plain numpy average linkage (Lance-Williams update), merging
  the closest pair of clusters until 15 remain (or fewer stocks if fewer than
  15 are eligible). Stocks are sorted by ticker first, and ties are broken by
  the first index (deterministic).
* Previous positions come from ctx.holdings: a positive weight means "held
  long", a negative weight "held short". On the first decision nothing is held,
  so no bonus applies.
* Long score = Sharpe + 0.025 if held long; short score = -Sharpe + 0.025 if
  held short. The long pick is the highest long score. The short pick is the
  highest short score among the cluster's other stocks. The bonuses could
  otherwise make one stock both picks, and the rules forbid that.
* Sharpe uses the sample standard deviation (ddof = 1).
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 126
N_CLUSTERS = 15
STICKY_BONUS = 0.025
LONG_TOTAL = 1.0
SHORT_TOTAL = -1.0


def _average_linkage(dist: np.ndarray, k: int) -> list[list[int]]:
    """Agglomerative average-linkage clustering down to k clusters."""
    n = dist.shape[0]
    d = dist.astype(float).copy()
    np.fill_diagonal(d, np.inf)
    sizes = np.ones(n)
    members: list[list[int]] = [[i] for i in range(n)]
    active = n
    while active > k:
        flat = int(np.argmin(d))
        i, j = divmod(flat, n)
        if i > j:
            i, j = j, i
        si, sj = sizes[i], sizes[j]
        merged = (si * d[i] + sj * d[j]) / (si + sj)
        d[i, :] = merged
        d[:, i] = merged
        d[i, i] = np.inf
        d[j, :] = np.inf
        d[:, j] = np.inf
        sizes[i] = si + sj
        members[i] = members[i] + members[j]
        members[j] = []
        active -= 1
    return [m for m in members if m]


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = WINDOW + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < WINDOW + 1:
            return {}
        window = prices.iloc[-(WINDOW + 1):]
        window = window.loc[:, window.notna().all(axis=0)]
        window = window[sorted(window.columns)]
        rets = window.pct_change().iloc[1:]
        std = rets.std(ddof=1)
        rets = rets.loc[:, (std > 0) & np.isfinite(std)]
        if rets.shape[1] < 2:
            return {}

        tickers = list(rets.columns)
        values = rets.to_numpy(dtype=float)
        sharpe = values.mean(axis=0) / values.std(axis=0, ddof=1) * math.sqrt(252.0)

        corr = np.corrcoef(values, rowvar=False)
        dist = 1.0 - np.abs(corr)
        np.fill_diagonal(dist, 0.0)
        clusters = _average_linkage(dist, min(N_CLUSTERS, len(tickers)))

        held = ctx.holdings
        long_bonus = np.array([STICKY_BONUS if held.get(t, 0.0) > 0 else 0.0 for t in tickers])
        short_bonus = np.array([STICKY_BONUS if held.get(t, 0.0) < 0 else 0.0 for t in tickers])
        long_score = sharpe + long_bonus
        short_score = -sharpe + short_bonus

        longs: list[str] = []
        shorts: list[str] = []
        for members in clusters:
            if len(members) < 2:
                continue
            idx = sorted(members)
            long_i = idx[int(np.argmax(long_score[idx]))]
            rest = [i for i in idx if i != long_i]
            short_i = rest[int(np.argmax(short_score[rest]))]
            longs.append(tickers[long_i])
            shorts.append(tickers[short_i])

        if not longs or not shorts:
            return {}
        out: dict[str, float] = {}
        for t in longs:
            out[t] = float(LONG_TOTAL / len(longs))
        for t in shorts:
            out[t] = float(SHORT_TOTAL / len(shorts))
        return out
