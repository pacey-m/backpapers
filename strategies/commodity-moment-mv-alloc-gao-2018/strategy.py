"""Quarterly mean-variance allocation with commodities and trend-based moments.

Paper: Gao, X. and Nardari, F. (2018), "Do Commodities Add Economic Value in
Asset Allocation? New Evidence from Time-Varying Moments", Journal of Financial
and Quantitative Analysis 53(1). doi:10.1017/s002210901700103x

Rules (meta.json "rules"):
1. Decisions are made only at the last session of March, June, September and
   December. On other month-ends, return no change to the existing weights.
   The strategy is called with M rebalancing.
2. Assets: SPY, IEF, DBC, GLD. Compute monthly returns from month-end adjusted
   closes.
3. Expected return forecast per asset: mu_i = 0.5 * (trailing 12-month return of
   the asset), clipped to the range [-0.10, +0.15] (annual units).
4. Covariance: sample covariance of monthly returns over the last 36 months,
   annualised (x12), blended 80/20 with its own diagonal (shrinkage).
5. Solve long-only mean-variance utility: maximise w'mu - (gamma/2) w'Sigma w
   with gamma = 5, subject to w_i >= 0 and sum(w) <= 1. The remainder is cash
   and earns nothing. Use a small projected-gradient or coordinate-ascent
   optimiser, deterministic.
6. Cap each single weight at 0.6. Set weights below 0.02 to zero.
7. Targets execute at the next session's close. There is no shorting and no
   leverage. The portfolio is expected to hold substantial cash when trends are
   negative, roughly 10-25% of the time fully in cash.

Implementation notes
* A quarter-end decision is a month-end session (ctx.is_month_end) in March,
  June, September or December. Every other call returns None (no change). The
  engine's forced first decision is not a month-end, so the strategy stays in
  cash until the first quarter-end.
* Month-end closes are the last close of each calendar month in the window; the
  decision date's close is the latest one.
* The engine passes at most ~700 sessions, which holds only about 33 monthly
  returns, so the covariance uses the last 36 monthly returns when available
  and otherwise all available ones (at least 30; with fewer, no change).
* The optimiser is projected gradient ascent from w = 0 with step
  1 / (gamma * largest eigenvalue of Sigma), a fixed number of iterations, and
  exact Euclidean projection onto {w >= 0, sum(w) <= 1}.
* Rule 6 is read as a post-processing step after the optimisation: weights are
  clipped at 0.6 (the excess stays in cash, not redistributed), then weights
  below 0.02 are set to zero.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

QUARTER_END_MONTHS = (3, 6, 9, 12)
TREND_MONTHS = 12
MU_SCALE = 0.5
MU_MIN = -0.10
MU_MAX = 0.15
COV_MONTHS = 36
MIN_COV_MONTHS = 30
SHRINK = 0.8          # weight on the sample covariance; 1 - SHRINK on its diagonal
GAMMA = 5.0
MAX_WEIGHT = 0.6
MIN_WEIGHT = 0.02
ITERATIONS = 5000


def _project(v: np.ndarray) -> np.ndarray:
    """Euclidean projection onto {w >= 0, sum(w) <= 1}."""
    w = np.maximum(v, 0.0)
    if w.sum() <= 1.0:
        return w
    u = np.sort(v)[::-1]
    css = np.cumsum(u)
    idx = np.arange(1, len(u) + 1)
    rho = int(np.nonzero(u - (css - 1.0) / idx > 0)[0][-1])
    theta = (css[rho] - 1.0) / (rho + 1)
    return np.maximum(v - theta, 0.0)


def _optimise(mu: np.ndarray, sigma: np.ndarray) -> np.ndarray:
    lmax = float(np.linalg.eigvalsh(sigma).max())
    w = np.zeros(len(mu))
    if not np.isfinite(lmax) or lmax <= 0.0:
        return w
    step = 1.0 / (GAMMA * lmax)
    for _ in range(ITERATIONS):
        w = _project(w + step * (mu - GAMMA * sigma @ w))
    return w


class Strategy(BaseStrategy):
    universe = ["SPY", "IEF", "DBC", "GLD"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if not (ctx.is_month_end and ctx.date.month in QUARTER_END_MONTHS):
            return None

        px = prices[self.universe]
        month_end = px.groupby(px.index.to_period("M")).last()
        rets = month_end.pct_change().iloc[1:].dropna()
        if len(rets) < MIN_COV_MONTHS or len(month_end) <= TREND_MONTHS:
            return None
        rets = rets.iloc[-COV_MONTHS:]

        trend = month_end.iloc[-1] / month_end.iloc[-1 - TREND_MONTHS] - 1.0
        mu = np.clip(MU_SCALE * trend.to_numpy(dtype=float), MU_MIN, MU_MAX)

        sample = rets.cov().to_numpy(dtype=float) * 12.0
        sigma = SHRINK * sample + (1.0 - SHRINK) * np.diag(np.diag(sample))
        if not (np.all(np.isfinite(mu)) and np.all(np.isfinite(sigma))):
            return None

        w = _optimise(mu, sigma)
        w = np.minimum(w, MAX_WEIGHT)
        w = np.where(w < MIN_WEIGHT, 0.0, w)
        return {t: float(w[i]) for i, t in enumerate(self.universe)}
