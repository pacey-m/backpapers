"""Minimum-variance large-cap stocks hedged against the market.

Paper: Reddy, B. A., Singh, B. B. and Kumari, CH V L L K. (2026), "Shifting
Efficient Frontiers in Contemporary Stock Markets: Evidence on the Time-Varying
Mean-Variance Opportunity Set of the Indian Equity Market, 2005-2026",
Restitution Law Review.
https://restitutionlawreview.co.uk/index.php/rlr/article/view/446

Rules (meta.json "rules"):
1. Rebalance on the last session of each month.
2. Build weekly closes from the daily data: the last available adjusted close of
   each calendar week up to and including the decision date (the current week
   counts, ending on the decision date). Keep the most recent 105 weekly closes,
   giving up to 104 simple weekly returns. If fewer than 100 weekly returns are
   available, hold no positions.
3. Eligible stocks are the S&P 500 members on the decision date that have a price
   at every one of those weekly closes. SPY is never part of the stock portfolio.
4. Estimate the covariance matrix of the eligible stocks' weekly returns with
   Ledoit-Wolf (2004) linear shrinkage toward a scaled identity matrix (average
   sample variance on the diagonal, zero elsewhere), using the data-driven
   shrinkage intensity clipped to [0, 1].
5. Find the stock weights that minimise portfolio variance subject to weights
   summing to 1, each weight between 0 and 0.10, and no short stock positions.
6. Set stock weights below 0.0001 to zero and rescale the rest to sum to 1.
7. Compute the weekly returns that these fixed weights would have had over the
   same window, and estimate their beta to SPY as their covariance with SPY's
   weekly returns divided by the variance of SPY's weekly returns.
8. Hold the stock weights long (100% of NAV in total) and a SPY weight equal to
   minus the beta, with the beta limited to the range 0 to 1. Gross exposure is
   therefore at most 2.
9. Hold these positions until the next month-end.

Implementation notes
* lookback = 500 sessions, about the most the index price history (from 2016)
  allows. That spans roughly 104 weekly closes, so the window usually holds
  slightly fewer than the 105-close maximum, within the "up to 104 returns" rule.
* Calendar weeks run Monday to Sunday.
* The quadratic programme is solved with accelerated projected gradient (FISTA),
  starting from equal weights. The projection onto the capped simplex finds its
  shift by bisection.
* With fewer than 10 eligible stocks the 10% cap cannot be met with weights
  summing to 1, so nothing is held.
* The engine's forced initial decision is treated like any month-end.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

HEDGE = "SPY"
MAX_CLOSES = 105
MIN_RETURNS = 100
MAX_STOCK_WEIGHT = 0.10
MIN_STOCK_WEIGHT = 0.0001
TOLERANCE = 1e-8
MAX_ITERATIONS = 5000
BISECTIONS = 60


def shrunk_covariance(returns: np.ndarray) -> np.ndarray:
    """Ledoit-Wolf shrinkage of the T x N returns toward a scaled identity."""
    x = returns - returns.mean(axis=0)
    t, n = x.shape
    sample = x.T @ x / t
    mu = float(np.trace(sample)) / n
    target = mu * np.eye(n)
    d2 = float(((sample - target) ** 2).sum())
    if d2 <= 0.0:
        return target
    row_norms = (x ** 2).sum(axis=1)
    spread = float((row_norms ** 2).sum()) - t * float((sample ** 2).sum())
    b2 = min(d2, spread / t ** 2)
    intensity = min(max(b2 / d2, 0.0), 1.0)
    return intensity * target + (1.0 - intensity) * sample


def project_capped_simplex(v: np.ndarray) -> np.ndarray:
    """Closest point to v with sum 1 and every entry in [0, MAX_STOCK_WEIGHT]."""
    low = float(v.min()) - MAX_STOCK_WEIGHT
    high = float(v.max())
    for _ in range(BISECTIONS):
        tau = 0.5 * (low + high)
        if np.clip(v - tau, 0.0, MAX_STOCK_WEIGHT).sum() > 1.0:
            low = tau
        else:
            high = tau
    return np.clip(v - 0.5 * (low + high), 0.0, MAX_STOCK_WEIGHT)


def min_variance_weights(sigma: np.ndarray) -> np.ndarray:
    """Long-only, capped, fully invested minimum-variance weights (FISTA)."""
    n = sigma.shape[0]
    w = np.full(n, 1.0 / n)
    largest = float(np.linalg.eigvalsh(sigma)[-1])
    if largest <= 0.0:
        return w
    step = 1.0 / (2.0 * largest)
    point = w
    momentum = 1.0
    for _ in range(MAX_ITERATIONS):
        new_w = project_capped_simplex(point - step * 2.0 * (sigma @ point))
        new_momentum = (1.0 + math.sqrt(1.0 + 4.0 * momentum ** 2)) / 2.0
        point = new_w + (momentum - 1.0) / new_momentum * (new_w - w)
        change = float(np.abs(new_w - w).max())
        w = new_w
        momentum = new_momentum
        if change < TOLERANCE:
            break
    return w


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = 500

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        weekly = prices.groupby(prices.index.to_period("W")).last().iloc[-MAX_CLOSES:]
        if len(weekly) - 1 < MIN_RETURNS or HEDGE not in weekly.columns:
            return {}

        complete = weekly.notna().all()
        if not complete[HEDGE]:
            return {}
        stocks = sorted(t for t in weekly.columns if t != HEDGE and complete[t])
        if len(stocks) * MAX_STOCK_WEIGHT < 1.0:
            return {}

        closes = weekly[stocks].to_numpy(dtype=float)
        returns = closes[1:] / closes[:-1] - 1.0
        w = min_variance_weights(shrunk_covariance(returns))
        w = np.where(w < MIN_STOCK_WEIGHT, 0.0, w)
        w = w / w.sum()

        spy = weekly[HEDGE].to_numpy(dtype=float)
        spy_returns = spy[1:] / spy[:-1] - 1.0
        spy_dev = spy_returns - spy_returns.mean()
        portfolio = returns @ w
        spy_var = float(spy_dev @ spy_dev)
        beta = float((portfolio - portfolio.mean()) @ spy_dev) / spy_var if spy_var > 0.0 else 0.0
        beta = min(max(beta, 0.0), 1.0)

        target = {t: float(x) for t, x in zip(stocks, w) if x > 0.0}
        target[HEDGE] = -beta
        return target
