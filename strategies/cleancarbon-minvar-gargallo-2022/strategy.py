"""Minimum-risk energy, clean energy and carbon portfolio with ADCC-GARCH.

Paper: Gargallo, P., Lample, L., Miguel, J. and Salvador, M. (2022), "Dynamic
risk management in European energy portfolios: Evolution of the role of clean
and carbon markets", Energy Reports. doi:10.1016/j.egyr.2022.11.146

Rules (meta.json "rules"):
1. Decide at every daily close using IXC, ICLN and KRBN. Take simple daily
   returns over the most recent 500 sessions on which all three have prices, or
   all available if fewer. Do nothing (hold cash) until at least 252 returns
   exist.
2. Subtract each asset's window mean from its returns to get residuals e, and
   let s2 be the window variance of e (divide by T).
3. For each asset fit an asymmetric GARCH (GJR) variance:
   h(t) = s2*(1 - alpha - beta - gamma/2) + alpha*e(t-1)^2
   + gamma*e(t-1)^2*[e(t-1)<0] + beta*h(t-1), starting at h(1) = s2.
4. Choose alpha from {0, 0.02, 0.05, 0.10}, gamma from {0, 0.05, 0.10} and beta
   from {0.80, 0.85, 0.90, 0.94, 0.97}, keeping only combinations with
   alpha + beta + gamma/2 < 0.999. Take the one with the highest Gaussian
   log-likelihood, -0.5*sum(ln h(t) + e(t)^2/h(t)).
5. Form standardised residuals z(t) = e(t)/sqrt(h(t)) and their negative parts
   n(t) = min(z(t), 0). Compute Qbar = average of z z' and Nbar = average of
   n n' over the window.
6. Run the asymmetric DCC recursion: Q(t) = (1-a-b)*Qbar - g*Nbar
   + a*z(t-1)z(t-1)' + b*Q(t-1) + g*n(t-1)n(t-1)', starting at Q(1) = Qbar.
   R(t) is Q(t) rescaled to a unit diagonal.
7. Choose a from {0.01, 0.02, 0.05, 0.08}, b from {0.85, 0.90, 0.93, 0.96,
   0.98} and g from {0, 0.02, 0.05}. Keep only combinations with
   a + b + g < 0.999 whose intercept matrix (1-a-b)*Qbar - g*Nbar is positive
   definite. Take the one with the highest correlation log-likelihood,
   -0.5*sum(ln det R(t) + z(t)' R(t)^-1 z(t)).
8. Forecast next session's covariance H = D R D, where R comes from one more
   step of the DCC recursion and D is the diagonal matrix of one-step-ahead
   GARCH volatilities.
9. Set weights to the global minimum-variance solution w = H^-1 1 / (1' H^-1 1).
   Short positions are allowed and the weights sum to 1.
10. If the sum of absolute weights exceeds 2, scale all weights by 2 divided by
    that sum; the rest stays uninvested.
11. Rebalance to the new weights every session.

Implementation notes
* lookback = 501 sessions (501 prices give the 500 returns). Sessions with any
  of the three prices missing are dropped before returns are computed; nothing
  is forward-filled. Because KRBN launched late, the engine starts the backtest
  only once it can fill the lookback.
* Grid searches are vectorised over parameter combinations and loop only over
  time. Grid order is (alpha, gamma, beta) and (a, b, g), last varying fastest;
  likelihoods equal up to rounding error count as ties and the first one wins.
* "Positive definite" means a smallest eigenvalue above 1e-10.
* If the estimate is degenerate (an asset with zero variance, or no admissible
  DCC combination), the portfolio is held in cash.
* The gross cap is applied with a 1e-12 relative margin so that rounding cannot
  push the sum of absolute weights above 2.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKERS = ["IXC", "ICLN", "KRBN"]
MAX_RETURNS = 500
MIN_RETURNS = 252
MAX_PERSISTENCE = 0.999
MIN_EIGENVALUE = 1e-10
TIE_TOL = 1e-9
GROSS_CAP = 2.0

ALPHAS = (0.0, 0.02, 0.05, 0.10)
GAMMAS = (0.0, 0.05, 0.10)
BETAS = (0.80, 0.85, 0.90, 0.94, 0.97)
GARCH_GRID = tuple(
    (alpha, gamma, beta)
    for alpha in ALPHAS
    for gamma in GAMMAS
    for beta in BETAS
    if alpha + beta + gamma / 2.0 < MAX_PERSISTENCE
)

DCC_A = (0.01, 0.02, 0.05, 0.08)
DCC_B = (0.85, 0.90, 0.93, 0.96, 0.98)
DCC_G = (0.0, 0.02, 0.05)
DCC_GRID = tuple(
    (a, b, g)
    for a in DCC_A
    for b in DCC_B
    for g in DCC_G
    if a + b + g < MAX_PERSISTENCE
)


def first_best(loglik: np.ndarray) -> int:
    """Index of the first combination (grid order) with the highest likelihood."""
    return int(np.argmax(loglik >= loglik.max() - TIE_TOL))


def fit_garch(e: np.ndarray, s2: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """GJR grid fit per asset: in-sample variances (T, N) and next variances (N,)."""
    alpha, gamma, beta = np.array(GARCH_GRID).T
    n_obs, n_assets = e.shape
    squared = e ** 2
    negative = np.where(e < 0.0, squared, 0.0)
    omega = (1.0 - alpha - beta - gamma / 2.0)[:, None] * s2[None, :]

    h = np.empty((n_obs, len(alpha), n_assets))
    h[0] = s2
    for t in range(1, n_obs):
        h[t] = (
            omega
            + alpha[:, None] * squared[t - 1]
            + gamma[:, None] * negative[t - 1]
            + beta[:, None] * h[t - 1]
        )
    loglik = -0.5 * np.sum(np.log(h) + squared[:, None, :] / h, axis=0)

    best = np.array([first_best(loglik[:, i]) for i in range(n_assets)])
    assets = np.arange(n_assets)
    h_best = h[:, best, assets]
    h_next = (
        omega[best, assets]
        + alpha[best] * squared[-1]
        + gamma[best] * negative[-1]
        + beta[best] * h_best[-1]
    )
    return h_best, h_next


def forecast_correlation(z: np.ndarray) -> np.ndarray | None:
    """Asymmetric DCC grid fit and the one-step-ahead correlation matrix."""
    n_obs, n_assets = z.shape
    neg = np.minimum(z, 0.0)
    outer_z = z[:, :, None] * z[:, None, :]
    outer_n = neg[:, :, None] * neg[:, None, :]
    q_bar = outer_z.mean(axis=0)
    n_bar = outer_n.mean(axis=0)

    a, b, g = np.array(DCC_GRID).T
    intercept = (1.0 - a - b)[:, None, None] * q_bar - g[:, None, None] * n_bar
    admissible = np.linalg.eigvalsh(intercept)[:, 0] > MIN_EIGENVALUE
    if not admissible.any():
        return None
    a = a[admissible][:, None, None]
    b = b[admissible][:, None, None]
    g = g[admissible][:, None, None]
    intercept = intercept[admissible]
    n_combos = len(intercept)

    q = np.empty((n_obs, n_combos, n_assets, n_assets))
    q[0] = q_bar
    for t in range(1, n_obs):
        q[t] = intercept + a * outer_z[t - 1] + b * q[t - 1] + g * outer_n[t - 1]

    scale = np.sqrt(np.diagonal(q, axis1=2, axis2=3))
    r = q / (scale[:, :, :, None] * scale[:, :, None, :])
    _, logdet = np.linalg.slogdet(r)
    rhs = np.broadcast_to(z[:, None, :, None], (n_obs, n_combos, n_assets, 1))
    solved = np.linalg.solve(r, rhs)[..., 0]
    quad = np.sum(solved * z[:, None, :], axis=2)
    loglik = -0.5 * np.sum(logdet + quad, axis=0)

    k = first_best(loglik)
    q_next = intercept[k] + a[k] * outer_z[-1] + b[k] * q[-1, k] + g[k] * outer_n[-1]
    scale_next = np.sqrt(np.diag(q_next))
    return q_next / np.outer(scale_next, scale_next)


class Strategy(BaseStrategy):
    universe = ["IXC", "ICLN", "KRBN"]
    rebalance = "D"
    lookback = MAX_RETURNS + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        closes = prices[TICKERS].dropna().to_numpy(dtype=float)
        if len(closes) < MIN_RETURNS + 1:
            return {}
        returns = (closes[1:] / closes[:-1] - 1.0)[-MAX_RETURNS:]

        e = returns - returns.mean(axis=0)
        s2 = np.mean(e ** 2, axis=0)
        if not np.all(s2 > 0.0):
            return {}

        h, h_next = fit_garch(e, s2)
        correlation = forecast_correlation(e / np.sqrt(h))
        if correlation is None:
            return {}

        vol = np.sqrt(h_next)
        covariance = correlation * np.outer(vol, vol)
        raw = np.linalg.solve(covariance, np.ones(len(TICKERS)))
        total = float(raw.sum())
        if not np.isfinite(total) or total <= 0.0:
            return {}
        w = raw / total

        gross = float(np.abs(w).sum())
        if gross > GROSS_CAP:
            w = w * (GROSS_CAP / gross) * (1.0 - 1e-12)
        return {ticker: float(w[i]) for i, ticker in enumerate(TICKERS)}
