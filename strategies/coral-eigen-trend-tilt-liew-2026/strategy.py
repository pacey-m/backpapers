"""CORAL-style eigen-direction trend tilt on the market portfolio.

Paper: Liew, J. and Liew, K. (2026), "Trust and Trend: How a Transformer Learns
Which Risk Premia to Believe", SSRN working paper. doi:10.2139/ssrn.7855381

Rules (meta.json "rules"):
1. Universe: SPY (market) and nine sector ETFs XLB, XLE, XLF, XLI, XLK, XLP,
   XLU, XLV, XLY.
2. At each month-end, compute daily simple returns of the nine sectors over the
   last 504 sessions (about 2 years) and their covariance matrix. Eigen-decompose it.
3. For each of the top 3 eigenvectors v_k (unit norm), build the direction's
   daily return series r_k = R @ v_k over the 504 sessions. Compute the trailing
   252-session mean return m_k (recent trend) and its t-statistic over those
   252 sessions.
4. A direction qualifies only if |t-stat| > 1.0 and m_k has the same sign as the
   mean of r_k over the full 504 sessions. Its signed vector is s_k = sign(m_k) * v_k.
5. Trust weight of a qualifying direction = its eigenvalue divided by the sum of
   the eigenvalues of all nine. Tilt raw = sum over qualifying k of trust_k * s_k.
6. If no direction qualifies, the tilt is zero and the portfolio is 100% SPY.
7. Otherwise make the tilt dollar-neutral by subtracting its mean across the nine
   sectors. Scale it so that the sum of positive tilt weights is 0.5 and the sum
   of negative tilt weights is -0.5.
8. Target weights: SPY = 1.0 plus the sector tilt weights. Total long is at most
   1.5 and total short at most 0.5, so gross is at most 2.0.
9. Rebalance monthly; trades execute at the next session's close.

Implementation notes
* 505 closes give the 504 daily returns; lookback = 520 leaves a margin. If fewer
  than 504 returns are available or any return is NaN, hold SPY only.
* Covariance is the sample covariance (ddof=1); eigenvectors from numpy.linalg.eigh
  (unit norm). Eigenvector sign is arbitrary, so it is fixed by sign(m_k).
* t-stat = m_k / (std_k / sqrt(252)) with the sample std (ddof=1) of the last 252
  values of r_k; a zero std or m_k = 0 means the direction does not qualify.
* After demeaning, positive and negative parts are each scaled to +0.5 / -0.5;
  if either side sums to zero, hold SPY only.
* The engine's forced first decision is not a month-end; the same rule is applied
  with the latest 504 sessions.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "SPY"
SECTORS = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]
LONG_WINDOW = 504
TREND_WINDOW = 252
TOP_K = 3
T_THRESHOLD = 1.0
SIDE = 0.5


class Strategy(BaseStrategy):
    universe = [MARKET] + SECTORS
    rebalance = "M"
    lookback = 520

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        market_only = {MARKET: 1.0}
        rets = prices[SECTORS].pct_change().iloc[1:].iloc[-LONG_WINDOW:]
        if len(rets) < LONG_WINDOW:
            return market_only
        R = rets.to_numpy(dtype=float)
        if not np.all(np.isfinite(R)):
            return market_only

        cov = np.cov(R, rowvar=False)
        eigvals, eigvecs = np.linalg.eigh(cov)
        total = float(eigvals.sum())
        if not np.isfinite(total) or total <= 0.0:
            return market_only
        order = np.argsort(eigvals)[::-1][:TOP_K]

        tilt = np.zeros(len(SECTORS))
        any_qualified = False
        for k in order:
            v = eigvecs[:, k]
            r_k = R @ v
            recent = r_k[-TREND_WINDOW:]
            m_k = float(recent.mean())
            sd = float(recent.std(ddof=1))
            if sd <= 0.0 or m_k == 0.0:
                continue
            t_stat = m_k / (sd / np.sqrt(TREND_WINDOW))
            full_mean = float(r_k.mean())
            if abs(t_stat) > T_THRESHOLD and np.sign(m_k) == np.sign(full_mean):
                trust = float(eigvals[k]) / total
                tilt = tilt + trust * np.sign(m_k) * v
                any_qualified = True

        if not any_qualified:
            return market_only

        tilt = tilt - tilt.mean()
        pos = np.clip(tilt, 0.0, None)
        neg = np.clip(tilt, None, 0.0)
        pos_sum = float(pos.sum())
        neg_sum = float(neg.sum())
        if pos_sum <= 0.0 or neg_sum >= 0.0:
            return market_only
        scaled = pos * (SIDE / pos_sum) + neg * (SIDE / -neg_sum)
        if not np.all(np.isfinite(scaled)):
            return market_only

        out: dict[str, float] = {MARKET: 1.0}
        for ticker, w in zip(SECTORS, scaled):
            out[ticker] = float(w)
        return out
