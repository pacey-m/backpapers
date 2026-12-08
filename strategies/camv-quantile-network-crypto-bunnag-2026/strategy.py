"""Connectedness-adjusted minimum-variance crypto portfolio (lower-tail quantile network).

Paper: Bunnag, T. (2026), "Joint Adaptive Quantile Network VAR and
Connectedness-Adjusted Portfolio Allocation: Evidence from Cryptocurrency
Markets", Preprints.org. doi:10.20944/preprints202611.1482.v1

Rules (meta.json "rules"):
1. Universe: BTC-USD, ETH-USD, BNB-USD, XRP-USD, ADA-USD (daily crypto
   calendar, closes at 24:00 UTC).
2. Rebalance on the last session of each week. At each rebalance, use the most
   recent 690 daily log returns of the five coins (the estimation window). If
   fewer than 690 returns are available for any coin, return no weights (stay
   in cash).
3. Quantile network: estimate a VAR(1) at quantile tau = 0.05 equation by
   equation. For each coin i, regress its return r_i,t on a constant and the
   five lagged returns r_j,t-1 by quantile regression at tau = 0.05. Solve it
   with iteratively reweighted least squares: start from OLS, then for 100
   iterations reweight each observation by tau/max(|e|,1e-6) if its residual
   e >= 0 and (1-tau)/max(|e|,1e-6) if e < 0, and re-solve weighted least
   squares.
4. Let A be the 5x5 lag-coefficient matrix (row i = coefficients of equation i
   on the lagged returns). Let Sigma be the sample covariance of the five
   equations' residuals. If the spectral radius of A is 0.99 or more, scale A
   by 0.99 divided by that radius.
5. Generalized FEVD (Diebold-Yilmaz, Pesaran-Shin) at horizon H = 10: the
   moving-average matrices are Psi_0 = I and Psi_h = A^h. For each pair (i, j),
   theta_ij = (1/Sigma_jj) * sum over h = 0..9 of (e_i' Psi_h Sigma e_j)^2,
   divided by sum over h = 0..9 of (e_i' Psi_h Sigma Psi_h' e_i). Normalise
   each row of theta to sum to 1.
6. Directional connectedness: FROM_i = sum over j != i of theta_ij;
   TO_i = sum over j != i of theta_ji; net transmitter score n_i = TO_i - FROM_i.
7. Scale the scores to [0, 1]: s_i = (n_i - min n) / (max n - min n). If max n
   equals min n, set all s_i = 0.
8. Minimum-variance weights: compute the sample covariance C of the last 250
   daily simple returns. Set w = C^-1 * 1 normalised to sum to 1, set negative
   weights to zero and renormalise to sum to 1. If C is singular, add 1e-8
   times the identity before inverting.
9. Connectedness adjustment: multiply each weight by m_i = 1 - 0.5 * s_i, so
   the strongest net transmitter's weight is halved and the strongest net
   receiver's weight is unchanged. Renormalise the result to sum to 1.
10. The portfolio is long-only and fully invested (weights sum to 1, no
    leverage, no cash) between rebalances.

Implementation notes
* lookback = 691 daily closes give exactly 690 log returns. The regressors are
  [1, r_{t-1}] for t = 2..690 of the window (689 observations per equation).
* If an IRLS weighted solve fails (singular or non-finite), that equation falls
  back to its OLS coefficients. Residuals for Sigma come from the final
  coefficients; Sigma uses ddof = 1.
* Singularity of C is detected by its numerical rank (np.linalg.matrix_rank).
* Degenerate cases (zero sum of C^-1 1, all weights clipped to zero, all
  adjusted weights zero, zero Sigma_jj or zero theta row) fall back to equal
  weights or zero contributions, so the output is always finite.
* Weekly decisions fall on Sunday (crypto calendar). The weights are re-sent
  at every weekly decision (a weekly rebalance), with no other trades.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKERS = ["BTC-USD", "ETH-USD", "BNB-USD", "XRP-USD", "ADA-USD"]
EST_WINDOW = 690          # log returns for the quantile VAR
COV_WINDOW = 250          # simple returns for the min-variance covariance
TAU = 0.05
IRLS_ITER = 100
EPS_RESID = 1e-6
MAX_RADIUS = 0.99
HORIZON = 10
RIDGE = 1e-8
ADJ_STRENGTH = 0.5


def _quantile_var(r: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Equation-by-equation VAR(1) quantile regression by IRLS. Returns (A, Sigma)."""
    y_all = r[1:]
    x = np.column_stack([np.ones(len(y_all)), r[:-1]])
    n = r.shape[1]
    a = np.zeros((n, n))
    resid = np.zeros_like(y_all)
    for i in range(n):
        y = y_all[:, i]
        beta_ols = np.linalg.lstsq(x, y, rcond=None)[0]
        beta = beta_ols
        try:
            for _ in range(IRLS_ITER):
                e = y - x @ beta
                w = np.where(e >= 0, TAU, 1.0 - TAU) / np.maximum(np.abs(e), EPS_RESID)
                xw = x * w[:, None]
                beta = np.linalg.solve(x.T @ xw, xw.T @ y)
            if not np.all(np.isfinite(beta)):
                beta = beta_ols
        except np.linalg.LinAlgError:
            beta = beta_ols
        a[i] = beta[1:]
        resid[:, i] = y - x @ beta
    sigma = np.cov(resid, rowvar=False)
    return a, sigma


def _net_scores(a: np.ndarray, sigma: np.ndarray) -> np.ndarray:
    """Min-max scaled net transmitter scores from the generalized FEVD."""
    n = a.shape[0]
    radius = float(np.max(np.abs(np.linalg.eigvals(a))))
    if radius >= MAX_RADIUS:
        a = a * (MAX_RADIUS / radius)
    num = np.zeros((n, n))
    den = np.zeros(n)
    for h in range(HORIZON):
        psi = np.linalg.matrix_power(a, h)
        ps = psi @ sigma
        num += ps ** 2
        den += np.diag(ps @ psi.T)
    sjj = np.diag(sigma)
    num = np.where(sjj[None, :] > 0, num / np.where(sjj > 0, sjj, 1.0)[None, :], 0.0)
    theta = np.where(den[:, None] > 0, num / np.where(den > 0, den, 1.0)[:, None], 0.0)
    row = theta.sum(axis=1)
    theta = np.where(row[:, None] > 0, theta / np.where(row > 0, row, 1.0)[:, None], 0.0)
    off = theta - np.diag(np.diag(theta))
    from_i = off.sum(axis=1)
    to_i = off.sum(axis=0)
    net = to_i - from_i
    lo, hi = float(net.min()), float(net.max())
    if not np.isfinite(lo) or not np.isfinite(hi) or hi == lo:
        return np.zeros(n)
    return (net - lo) / (hi - lo)


def _min_variance(simple: np.ndarray) -> np.ndarray:
    n = simple.shape[1]
    c = np.cov(simple, rowvar=False)
    if np.linalg.matrix_rank(c) < n:
        c = c + RIDGE * np.eye(n)
    try:
        raw = np.linalg.solve(c, np.ones(n))
    except np.linalg.LinAlgError:
        raw = np.linalg.solve(c + RIDGE * np.eye(n), np.ones(n))
    total = float(raw.sum())
    if not np.isfinite(total) or total == 0.0:
        return np.full(n, 1.0 / n)
    w = np.clip(raw / total, 0.0, None)
    s = float(w.sum())
    if s <= 0.0:
        return np.full(n, 1.0 / n)
    return w / s


class Strategy(BaseStrategy):
    universe = TICKERS
    rebalance = "W"
    lookback = EST_WINDOW + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        window = prices[TICKERS].iloc[-(EST_WINDOW + 1):]
        if len(window) < EST_WINDOW + 1 or window.isna().to_numpy().any():
            return {}
        values = window.to_numpy(dtype=float)
        if np.any(values <= 0):
            return {}

        log_ret = np.diff(np.log(values), axis=0)
        a, sigma = _quantile_var(log_ret)
        scores = _net_scores(a, sigma)

        simple = values[1:] / values[:-1] - 1.0
        w = _min_variance(simple[-COV_WINDOW:])

        adj = w * (1.0 - ADJ_STRENGTH * scores)
        total = float(adj.sum())
        if not np.isfinite(total) or total <= 0.0:
            adj = np.full(len(TICKERS), 1.0 / len(TICKERS))
        else:
            adj = adj / total
        return {t: float(adj[k]) for k, t in enumerate(TICKERS)}
