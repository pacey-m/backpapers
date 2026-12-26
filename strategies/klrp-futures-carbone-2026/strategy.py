"""Cluster-divergence risk budgeting across asset-class futures.

Paper: Carbone, A., Ponta, L., Riso, L. and Zoia, M. G. (2026), "Entropy-informed
risk parity and structural risk allocation", International Review of Financial
Analysis. doi:10.1016/j.irfa.2026.105551

Rules (meta.json "rules"):
1. Universe: ES=F, ZN=F, GC=F, CL=F, ZC=F, 6E=F. Decide at the last session of
   each month, using all daily closes available up to and including that date
   (expanding window, limited by the engine to about 700 sessions).
2. Compute simple daily returns of each future and keep only the dates on which
   all six returns exist. If fewer than 252 such returns are available, hold no
   positions.
3. Volatility series for each market: v_t = sample standard deviation (ddof=1)
   of the 10 daily returns ending at t.
4. For each moving-average window n in {5, 10, 20, 40, 60}: compute m_t, the
   simple mean of the n values of v ending at t, and mark each t as 'above' if
   v_t >= m_t and 'below' otherwise.
5. A crossing is a date whose mark differs from the previous date's mark.
   Cluster durations tau are the numbers of sessions between consecutive
   crossings. The incomplete segments before the first crossing and after the
   last one are discarded.
6. For each n, let P(tau) be the relative frequency of each integer duration tau
   from 1 to the longest observed duration tau_max. Let the reference Q(tau) be
   tau^(-1.5) (the random-walk case, Hurst exponent 0.5), normalised to sum to 1
   over 1..tau_max.
7. For each n, compute the Kullback-Leibler divergence D_n = sum of
   P(tau) * ln(P(tau) / Q(tau)) over the durations with P(tau) > 0. A market's
   divergence D_i is the average of D_n over the five windows, with a floor of
   0.000001.
8. Risk budgets: b_i = (1 / D_i) / sum over all six markets of (1 / D_j).
9. Covariance matrix S: sample covariance of the daily returns over the same
   expanding window.
10. Find the long-only weights whose risk contributions match the budgets:
    minimise 0.5 * w'Sw - sum of b_i * ln(w_i) with w_i > 0 (cyclical coordinate
    descent), then rescale w to sum to 1.
11. Hold these weights as notional exposure (gross 100% of NAV, no leverage, no
    shorts) until the next month-end. The strategy is always invested.

Implementation notes
* lookback = 700 sessions is the cap on the expanding window (699 returns).
* Non-finite returns are dropped before aligning the six markets. Volatility,
  durations (counted in rows) and covariance all use this aligned panel.
* The undefined leading values of v and m are dropped before marking, so warm-up
  values never create crossings.
* A window with fewer than two crossings has no duration and is left out of a
  market's average. If any market has no usable window, all six get equal
  budgets.
* Coordinate descent starts at w_i = 1/sqrt(S_ii) and stops when the largest
  change is below 1e-10 or after 1000 sweeps.
* If a market has zero return variance, the problem has no solution and no
  positions are held.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKERS = ["ES=F", "ZN=F", "GC=F", "CL=F", "ZC=F", "6E=F"]
MIN_RETURNS = 252
VOL_WINDOW = 10
MA_WINDOWS = (5, 10, 20, 40, 60)
REFERENCE_EXPONENT = 1.5
DIVERGENCE_FLOOR = 1e-6
TOLERANCE = 1e-10
MAX_SWEEPS = 1000


def window_divergence(vol: pd.Series, window: int) -> float | None:
    """KL divergence of cluster durations from the power law, or None if undefined."""
    mean = vol.rolling(window).mean().dropna()
    above = vol.loc[mean.index].to_numpy() >= mean.to_numpy()
    crossings = np.flatnonzero(above[1:] != above[:-1]) + 1
    if len(crossings) < 2:
        return None
    counts = np.bincount(np.diff(crossings))[1:]
    p = counts / counts.sum()
    q = np.arange(1, len(counts) + 1, dtype=float) ** -REFERENCE_EXPONENT
    q = q / q.sum()
    seen = p > 0
    return float(np.sum(p[seen] * np.log(p[seen] / q[seen])))


def market_divergence(vol: pd.Series) -> float | None:
    """Average divergence over the usable windows, floored; None if there are none."""
    values = [window_divergence(vol, n) for n in MA_WINDOWS]
    usable = [d for d in values if d is not None]
    if not usable:
        return None
    return max(sum(usable) / len(usable), DIVERGENCE_FLOOR)


def risk_budget_weights(cov: np.ndarray, budgets: np.ndarray) -> np.ndarray:
    """Long-only risk-budgeting weights by cyclical coordinate descent, summing to 1."""
    w = 1.0 / np.sqrt(np.diag(cov))
    for _ in range(MAX_SWEEPS):
        largest_change = 0.0
        for i in range(len(w)):
            variance = cov[i, i]
            cross = float(cov[i] @ w) - variance * w[i]
            updated = (-cross + np.sqrt(cross ** 2 + 4.0 * variance * budgets[i])) / (2.0 * variance)
            largest_change = max(largest_change, abs(updated - w[i]))
            w[i] = updated
        if largest_change < TOLERANCE:
            break
    return w / w.sum()


class Strategy(BaseStrategy):
    universe = ["ES=F", "ZN=F", "GC=F", "CL=F", "ZC=F", "6E=F"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        returns = prices[TICKERS].pct_change()
        returns = returns.replace([np.inf, -np.inf], np.nan).dropna()
        if len(returns) < MIN_RETURNS:
            return {}

        cov = returns.cov().to_numpy()
        if not np.all(np.diag(cov) > 0.0):
            return {}

        vol = returns.rolling(VOL_WINDOW).std(ddof=1).dropna()
        divergences = [market_divergence(vol[t]) for t in TICKERS]
        if any(d is None for d in divergences):
            budgets = np.full(len(TICKERS), 1.0 / len(TICKERS))
        else:
            inverse = 1.0 / np.array(divergences, dtype=float)
            budgets = inverse / inverse.sum()

        w = risk_budget_weights(cov, budgets)
        return {t: float(w[i]) for i, t in enumerate(TICKERS)}
