"""AI-linkage minimum connectedness portfolio on China's industrial chain.

Paper: Yang, X., Gao, W. and Jiang, Y. (2026), "Dynamic Linkages and Asset
Allocation Across China's Industrial Chain in the AI Era", Mathematics.
doi:10.3390/math14214046

Rules (meta.json "rules"):
1. Instruments: PICK (upstream), CNXT (midstream), CHIQ (downstream) and ROBO
   (AI signal, always weight 0). Decide on the last session of each week.
2. Take daily simple returns of the four ETFs over the most recent 500 sessions
   where all four have prices (use all available if fewer). If fewer than 400
   returns are available, hold cash.
3. For each of the four return series, fit an AR(1) with intercept by least
   squares on the window and keep the residuals e_t.
4. For each residual series, compute a GARCH(1,1) variance with fixed
   alpha = 0.05 and beta = 0.90, with variance targeting:
   omega = var(e) * (1 - alpha - beta), h_1 = var(e),
   h_t = omega + alpha * e_(t-1)^2 + beta * h_(t-1).
   Standardise: z_t = e_t / sqrt(h_t).
5. For each stage i, run a DCC(1,1) between z_i and z_ROBO with fixed a = 0.03
   and b = 0.95: Qbar is the average of the outer products of (z_i, z_ROBO) over
   the window, Q_1 = Qbar,
   Q_t = (1 - a - b) * Qbar + a * z_(t-1) z_(t-1)' + b * Q_(t-1).
   The correlation is rho_t = Q12 / sqrt(Q11 * Q22).
6. The stage's dynamic AI response is
   beta_(i,t) = rho_t * sqrt(h_(i,t) / h_(ROBO,t)).
7. Discard the first 100 beta observations. Take daily first differences of the
   three beta series, then subtract each series' mean and divide by its standard
   deviation over the remaining window. Call the resulting 3-vector x_t.
8. Estimate a TVP-VAR(1) without intercept on x_t with a Kalman filter and
   forgetting factors kappa1 = 0.99 (coefficients) and kappa2 = 0.96 (error
   covariance). Initialise the coefficients, their covariance and the error
   covariance from an OLS VAR(1) on the first 100 observations of x_t, then
   filter over the remaining observations.
9. At each filter step: P_pred = P / kappa1; v = x_t - Z_t a;
   S = Sigma + Z_t P_pred Z_t'; K = P_pred Z_t' S^-1; a = a + K v;
   P = (I - K Z_t) P_pred; then, with the updated residual u = x_t - Z_t a,
   Sigma = kappa2 * Sigma + (1 - kappa2) * u u'. Here a is the stacked
   coefficient vector and Z_t holds the lagged x_(t-1).
10. Using the final coefficient matrix A and error covariance Sigma, compute the
    generalised forecast error variance decomposition with a 10-step horizon
    (h = 0..9, Psi_h = A^h): theta_ij = (1 / Sigma_jj) *
    sum_h (e_i' Psi_h Sigma e_j)^2 / sum_h (e_i' Psi_h Sigma Psi_h' e_i).
    Normalise each row to sum to 1, giving C_ij.
11. Build the pairwise connectedness matrix M with M_ii = 1 and
    M_ij = 2 * (C_ij + C_ji) / (C_ii + C_ij + C_ji + C_jj).
12. Weights are w = M^-1 1 / (1' M^-1 1), using the pseudo-inverse. Set negative
    weights to zero and rescale the rest to sum to 1 (long-only, fully
    invested, no leverage).
13. Hold these weights in PICK, CNXT and CHIQ until the next weekly decision.
    The portfolio is expected to be invested all the time once it has started.

Implementation notes
* lookback = 501 prices give the 500 returns. Dates with any of the four prices
  missing are dropped before returns are computed.
* var(e) is the population variance (ddof = 0). The standardisation in rule 7
  uses the sample standard deviation (ddof = 1).
* rho is clipped to [-0.999, 0.999].
* OLS initialisation: the first 100 observations of x_t (99 regression rows), no
  intercept; Sigma0 is the residual cross-product divided by the number of rows.
  The coefficient vector stacks the rows of A (one equation after another), so
  Z_t = kron(I, x_(t-1)') and P0 = kron(Sigma0, (X'X)^-1). Filtering starts at
  observation 101.
* P and Sigma are symmetrised after each update.
* If any result is not finite (or a linear solve fails), return None: no change,
  which is cash on the first decision.
* If all clipped weights are zero, the three stages get equal weights.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

STAGES = ["PICK", "CNXT", "CHIQ"]
SIGNAL = "ROBO"
RETURN_WINDOW = 500
MIN_RETURNS = 400
GARCH_ALPHA = 0.05
GARCH_BETA = 0.90
DCC_A = 0.03
DCC_B = 0.95
RHO_LIMIT = 0.999
BETA_BURN_IN = 100
VAR_INIT = 100
KAPPA_COEF = 0.99
KAPPA_COV = 0.96
HORIZON = 10


def _ar1_residuals(r: np.ndarray) -> np.ndarray:
    design = np.column_stack([np.ones(len(r) - 1), r[:-1]])
    coef = np.linalg.lstsq(design, r[1:], rcond=None)[0]
    return r[1:] - design @ coef


def _garch_variance(e: np.ndarray) -> np.ndarray:
    var = float(np.var(e))
    omega = var * (1.0 - GARCH_ALPHA - GARCH_BETA)
    h = np.empty(len(e))
    h[0] = var
    for t in range(1, len(e)):
        h[t] = omega + GARCH_ALPHA * e[t - 1] ** 2 + GARCH_BETA * h[t - 1]
    return h


def _dcc_correlation(z_stage: np.ndarray, z_signal: np.ndarray) -> np.ndarray:
    z = np.column_stack([z_stage, z_signal])
    qbar = z.T @ z / len(z)
    q = qbar
    rho = np.empty(len(z))
    for t in range(len(z)):
        if t > 0:
            q = (1.0 - DCC_A - DCC_B) * qbar + DCC_A * np.outer(z[t - 1], z[t - 1]) + DCC_B * q
        rho[t] = q[0, 1] / np.sqrt(q[0, 0] * q[1, 1])
    return np.clip(rho, -RHO_LIMIT, RHO_LIMIT)


def _ai_responses(returns: np.ndarray) -> np.ndarray:
    """Dynamic AI betas, one column per stage. The last column of returns is the signal."""
    residuals = [_ar1_residuals(returns[:, k]) for k in range(returns.shape[1])]
    variances = [_garch_variance(e) for e in residuals]
    z = [e / np.sqrt(h) for e, h in zip(residuals, variances)]
    betas = [
        _dcc_correlation(z[i], z[-1]) * np.sqrt(variances[i] / variances[-1])
        for i in range(len(STAGES))
    ]
    return np.column_stack(betas)


def _tvp_var(x: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Final coefficient matrix and error covariance of the TVP-VAR(1)."""
    n = x.shape[1]
    lagged = x[: VAR_INIT - 1]
    target = x[1:VAR_INIT]
    coef = np.linalg.lstsq(lagged, target, rcond=None)[0]
    resid = target - lagged @ coef
    sigma = resid.T @ resid / len(resid)
    a = coef.T.ravel()
    p = np.kron(sigma, np.linalg.pinv(lagged.T @ lagged))
    identity = np.eye(n * n)
    for t in range(VAR_INIT, len(x)):
        z = np.kron(np.eye(n), x[t - 1][None, :])
        p_pred = p / KAPPA_COEF
        v = x[t] - z @ a
        s = sigma + z @ p_pred @ z.T
        gain = np.linalg.solve(s, z @ p_pred).T
        a = a + gain @ v
        p = (identity - gain @ z) @ p_pred
        p = (p + p.T) / 2.0
        u = x[t] - z @ a
        sigma = KAPPA_COV * sigma + (1.0 - KAPPA_COV) * np.outer(u, u)
        sigma = (sigma + sigma.T) / 2.0
    return a.reshape(n, n), sigma


def _gfevd(a: np.ndarray, sigma: np.ndarray) -> np.ndarray:
    n = len(sigma)
    psi = np.eye(n)
    numerator = np.zeros((n, n))
    denominator = np.zeros(n)
    for _ in range(HORIZON):
        response = psi @ sigma
        numerator += response ** 2
        denominator += np.diag(response @ psi.T)
        psi = a @ psi
    theta = numerator / np.diag(sigma)[None, :] / denominator[:, None]
    return theta / theta.sum(axis=1, keepdims=True)


def _pairwise_connectedness(c: np.ndarray) -> np.ndarray:
    own = np.diag(c)
    pair = c + c.T
    m = 2.0 * pair / (own[:, None] + pair + own[None, :])
    np.fill_diagonal(m, 1.0)
    return m


def _stage_weights(returns: np.ndarray) -> np.ndarray | None:
    """Long-only minimum connectedness weights, or None if anything is not finite."""
    betas = _ai_responses(returns)[BETA_BURN_IN:]
    changes = np.diff(betas, axis=0)
    x = (changes - changes.mean(axis=0)) / changes.std(axis=0, ddof=1)
    if not np.isfinite(x).all():
        return None
    a, sigma = _tvp_var(x)
    if not (np.isfinite(a).all() and np.isfinite(sigma).all()):
        return None
    m = _pairwise_connectedness(_gfevd(a, sigma))
    if not np.isfinite(m).all():
        return None
    raw = np.linalg.pinv(m) @ np.ones(len(STAGES))
    w = raw / raw.sum()
    if not np.isfinite(w).all():
        return None
    w = np.clip(w, 0.0, None)
    total = w.sum()
    if total <= 0.0:
        return np.full(len(STAGES), 1.0 / len(STAGES))
    return w / total


class Strategy(BaseStrategy):
    universe = ["PICK", "CNXT", "CHIQ", "ROBO"]
    rebalance = "W"
    lookback = RETURN_WINDOW + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        priced = prices[STAGES + [SIGNAL]].dropna()
        returns = priced.pct_change().iloc[1:].iloc[-RETURN_WINDOW:]
        if len(returns) < MIN_RETURNS:
            return {}

        try:
            w = _stage_weights(returns.to_numpy(dtype=float))
        except np.linalg.LinAlgError:
            return None
        if w is None:
            return None

        target = {ticker: float(w[i]) for i, ticker in enumerate(STAGES)}
        target[SIGNAL] = 0.0
        return target
