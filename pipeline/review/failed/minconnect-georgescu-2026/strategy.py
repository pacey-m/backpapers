"""Minimum connectedness portfolio of payment processors and banks, market-hedged.

Paper: Georgescu, I. A. and Kinnunen, J. (2026), "Connectedness Between Digital
Payment Processors and Legacy Banks: An R2 Decomposition Approach to Portfolio
Construction", FinTech. doi:10.3390/fintech5040103

Rules (meta.json "rules"):
1. Universe: payment companies V, MA, PYPL, XYZ, FISV, GPN and banks JPM, BAC,
   WFC, C, USB, PNC (12 stocks). SPY is used only as the hedge and does not
   enter the estimation.
2. Decide on the last session of each month. Take the latest 200 daily simple
   returns of the 12 stocks, up to and including that day, together with each
   stock's one-day lag (201 returns are needed, giving 200 paired observations
   of current and lagged returns).
3. For each stock i, the dependent variable is its return on day t. The 23
   regressors are the day-t returns of the other 11 stocks and the day t-1
   returns of all 12 stocks (including stock i).
4. Decompose the regression R-squared into one non-negative share per regressor
   with the Genizi method. Let Rxx be the correlation matrix of the regressors
   and rxy their correlations with the dependent variable. Take the symmetric
   square root of Rxx from its eigendecomposition. Compute b = (Rxx^(-1/2)) rxy.
   The vector of shares is the element-wise square of Rxx^(1/2), multiplied by
   the element-wise square of b. The shares sum to the R-squared.
5. For each pair i not equal to j, the connectedness share s_ij is the share of
   stock j's day-t return plus the share of stock j's day t-1 return in the
   regression for stock i. The own share is s_ii = 1 minus the sum of s_ij over
   all j other than i (this includes the unexplained part and the own lag).
6. Build the 12x12 pairwise connectedness matrix P: for i not equal to j,
   P_ij = 2 (s_ij + s_ji) / (s_ii + s_ij + s_ji + s_jj). Set every diagonal
   element to 1.
7. Compute the raw weights w = P^(-1) 1 / (1' P^(-1) 1), where 1 is a vector of
   ones. Set negative weights to zero and rescale the rest so that the 12
   weights sum to 1.
8. Hold the 12 stocks at these weights (+100% of NAV in total) and SPY at -100%
   of NAV.
9. If there are not yet 201 valid returns for all 12 stocks, hold nothing (all
   weights zero). Weights are reset only at month-end.

Implementation notes
* 201 returns need 202 closes, so lookback = 202.
* Correlations come from the 200 paired observations (demeaned, standardised).
  Eigenvalues of Rxx are floored at 1e-10 before taking the roots.
* A stock with no variation in the window has no correlation, so its returns
  count as not valid and nothing is held.
* P^(-1) 1 is solved directly, with the pseudo-inverse if P is singular. If P is
  not finite, 1' P^(-1) 1 is not positive and finite, or no weight is positive
  after clipping, the 12 stocks are equally weighted.
* All weights, SPY included, are multiplied by 0.9999 so that floating-point
  error cannot push gross exposure above the limit of 2.
* The engine's one forced initial decision is not a month-end; the same
  calculation is applied to the data available then.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

STOCKS = ["V", "MA", "PYPL", "XYZ", "FISV", "GPN", "JPM", "BAC", "WFC", "C", "USB", "PNC"]
HEDGE = "SPY"
N_OBS = 200
EIGEN_FLOOR = 1e-10
SCALE = 0.9999


def genizi_shares(rxx: np.ndarray, rxy: np.ndarray) -> np.ndarray:
    """Genizi decomposition of the R-squared: one share per regressor."""
    values, vectors = np.linalg.eigh(rxx)
    roots = np.sqrt(np.maximum(values, EIGEN_FLOOR))
    root = (vectors * roots) @ vectors.T
    inverse_root = (vectors / roots) @ vectors.T
    b = inverse_root @ rxy
    return (root ** 2) @ (b ** 2)


def connectedness_shares(corr: np.ndarray, n: int) -> np.ndarray:
    """n x n matrix s from the correlations of [day-t returns, day t-1 returns]."""
    s = np.zeros((n, n))
    for i in range(n):
        others = [j for j in range(n) if j != i]
        regressors = others + list(range(n, 2 * n))
        shares = genizi_shares(corr[np.ix_(regressors, regressors)], corr[regressors, i])
        current = shares[: n - 1]
        lagged = shares[n - 1:]
        s[i, others] = current + lagged[others]
        s[i, i] = 1.0 - s[i, others].sum()
    return s


def min_connectedness_weights(s: np.ndarray) -> np.ndarray:
    """Long-only weights (summing to 1) from the pairwise connectedness matrix."""
    n = s.shape[0]
    equal = np.full(n, 1.0 / n)
    own = np.diag(s)
    pair = s + s.T
    p = 2.0 * pair / (own[:, None] + own[None, :] + pair)
    np.fill_diagonal(p, 1.0)
    if not np.isfinite(p).all():
        return equal

    ones = np.ones(n)
    try:
        x = np.linalg.solve(p, ones)
    except np.linalg.LinAlgError:
        x = np.linalg.pinv(p) @ ones

    total = float(x.sum())
    if not np.isfinite(total) or total <= 0.0:
        return equal
    w = np.maximum(x / total, 0.0)
    positive = float(w.sum())
    if not np.isfinite(positive) or positive <= 0.0:
        return equal
    return w / positive


class Strategy(BaseStrategy):
    universe = STOCKS + [HEDGE]
    rebalance = "M"
    lookback = N_OBS + 2

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}

        closes = prices[STOCKS]
        returns = (closes / closes.shift(1) - 1.0).iloc[1:].iloc[-(N_OBS + 1):]
        r = returns.to_numpy(dtype=float)
        if len(r) < N_OBS + 1 or not np.isfinite(r).all():
            return flat

        # Columns: the 12 day-t returns, then the 12 day t-1 returns.
        data = np.hstack([r[1:], r[:-1]])
        std = data.std(axis=0)
        if not (std > 0.0).all():
            return flat
        z = (data - data.mean(axis=0)) / std
        corr = z.T @ z / len(z)

        w = min_connectedness_weights(connectedness_shares(corr, len(STOCKS)))
        target = {t: float(w[k]) * SCALE for k, t in enumerate(STOCKS)}
        target[HEDGE] = -SCALE
        return target
