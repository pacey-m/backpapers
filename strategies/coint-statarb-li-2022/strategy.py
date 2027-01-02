"""Eigenportfolio statistical arbitrage with factor-neutral optimal weights.

Paper: Li, T. N. and Papanicolaou, A. (2022), "Statistical Arbitrage for Multiple
Co-Integrated Stocks", Applied Mathematics & Optimization 86(1), 12.
doi:10.1007/s00245-022-09838-3 (arXiv:1908.02164)

Rules (meta.json "rules"):
1. Every 15 NYSE sessions is an estimation date, counted from the first session
   of the price history. Parameters are estimated from the 220 daily returns
   ending on that date, using the S&P 500 members with a complete set of closes
   in the window. They are held unchanged for that date and the following 14
   sessions. Weights are recomputed every day and traded at the next close.
2. Factors: take the correlation matrix of the members' daily returns and its six
   leading eigenvectors. Each eigenportfolio weights stock i by its eigenvector
   entry divided by the stock's return standard deviation. The first
   eigenportfolio's weights are rescaled to sum to 1. Each factor's daily return
   is the weighted sum of the stock returns.
3. Survivorship adjustment: regress the first factor's daily return on SPY's
   daily return with an intercept. Subtract that intercept from every stock's
   daily return in the window, and so also from the first factor.
4. For each stock, regress its adjusted daily returns on the six factor returns
   by OLS with an intercept. Keep the loadings beta, and set c = 252 times the
   intercept. The spread Z is the cumulative sum of the daily residuals from the
   start of the window.
5. Co-integration test: augmented Dickey-Fuller test on each Z with a constant,
   no trend and one lagged difference. A stock passes if the t-statistic is below
   -3.46.
6. Mean-reversion speed of a passing stock: delta = -252 * ln(rho), where rho is
   the lag-1 autocorrelation of Z; require 0 < rho < 1. Select the 15 stocks with
   the largest delta, or all passing stocks if fewer than 15. With six or fewer
   stocks hold only cash until the next estimation date.
7. theta is the average of Z over the window. Sigma is the Ledoit-Wolf shrinkage
   covariance (scaled-identity target) of the regression residuals, times 252.
   The first factor's drift is 252 times SPY's mean daily return in the window,
   the other five factor drifts are zero. mu = c + beta_1 * (first factor drift)
   + delta * theta, and m = mu - 0.01.
8. With B the (stocks x 6) loadings,
   A = inv(Sigma) - inv(Sigma) B inv(B' inv(Sigma) B) B' inv(Sigma).
9. gamma = -20, kappa = gamma/(1-gamma), D = diag(delta),
   Q = Sigma + kappa * Sigma A Sigma, M = D + kappa * Sigma A D. Solve
   C Q C - C M - M' C + kappa * D A D = 0 for the symmetric, negative
   semi-definite, stabilising solution C.
10. Solve (M' - C Q) b = C D theta + kappa * (C Sigma - D) A m for b.
11. Daily signal: z is each selected stock's spread today: Z at the estimation
    date plus the sum of later daily residuals, using the frozen eigenportfolio
    weights, betas and adjustment. pi = A [m - D z + Sigma (b + C z)] / (1 - gamma),
    not normalised or rescaled.
12. If the sum of absolute values of pi is 2 or less, hold pi as it is. Only when
    it exceeds 2, multiply all weights by 2 divided by that sum. All other stocks
    and SPY get zero weight, and a selected stock that no longer has a price or
    has left the index gets zero. Uninvested cash earns nothing.

Implementation notes
* expanding = True, so the first row of ``prices`` is the first session of the
  price history and the estimation date is the latest row whose position is a
  multiple of 15.
* No state is kept, so the estimates are rebuilt on every call from the window
  ending on the estimation date. The engine passes only the decision date's
  members, so "the members" are today's members with complete closes in that
  window. An index change within a cycle therefore slightly changes the factors,
  and another stock can take the place of a selected one that has left.
* All six factors are built from the adjusted stock returns. For the first one
  (weights summing to 1) this is the factor return minus the intercept.
* After the estimation date a missing close counts as a zero return.
* If the linear algebra fails or the Riccati equation does not have exactly one
  stable eigenvalue per stock, the strategy holds cash.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL = "SPY"
CYCLE = 15
WINDOW = 220
FACTORS = 6
MAX_STOCKS = 15
ADF_CRITICAL = -3.46
GAMMA = -20.0
RATE = 0.01
ANNUAL = 252.0
MAX_GROSS = 2.0


def _adf_t(z: np.ndarray) -> np.ndarray:
    """t-statistic of Z(t-1) in dZ(t) = a + g Z(t-1) + h dZ(t-1), one per column."""
    dz = np.diff(z, axis=0)
    y = dz[1:] - dz[1:].mean(axis=0)
    x1 = z[1:-1] - z[1:-1].mean(axis=0)
    x2 = dz[:-1] - dz[:-1].mean(axis=0)
    s11, s22, s12 = (x1 * x1).sum(axis=0), (x2 * x2).sum(axis=0), (x1 * x2).sum(axis=0)
    s1y, s2y = (x1 * y).sum(axis=0), (x2 * y).sum(axis=0)
    with np.errstate(divide="ignore", invalid="ignore"):
        det = s11 * s22 - s12 ** 2
        g = (s22 * s1y - s12 * s2y) / det
        h = (s11 * s2y - s12 * s1y) / det
        ssr = (y * y).sum(axis=0) - g * s1y - h * s2y
        return g / np.sqrt(ssr / (len(y) - 3) * s22 / det)


def _lag_correlation(z: np.ndarray) -> np.ndarray:
    now = z[1:] - z[1:].mean(axis=0)
    before = z[:-1] - z[:-1].mean(axis=0)
    with np.errstate(divide="ignore", invalid="ignore"):
        return (now * before).sum(axis=0) / np.sqrt((now ** 2).sum(axis=0) * (before ** 2).sum(axis=0))


def _ledoit_wolf(resid: np.ndarray) -> np.ndarray:
    """Annualised covariance shrunk towards a scaled identity."""
    x = resid - resid.mean(axis=0)
    n_obs, n_stocks = x.shape
    sample = x.T @ x / n_obs
    mean_var = np.trace(sample) / n_stocks
    target = mean_var * np.eye(n_stocks)
    d2 = float(((sample - target) ** 2).sum())
    b2 = float(((x[:, :, None] * x[:, None, :] - sample) ** 2).sum()) / n_obs ** 2
    shrink = min(b2, d2) / d2 if d2 > 0.0 else 0.0
    return ANNUAL * (shrink * target + (1.0 - shrink) * sample)


def _riccati(q: np.ndarray, m_mat: np.ndarray, w: np.ndarray) -> np.ndarray | None:
    """Stabilising C of C Q C - C M - M' C - W = 0 (with W = -kappa D A D)."""
    n = len(q)
    a0 = -m_mat
    hamiltonian = np.block([[a0, -q], [-w, -a0.T]])
    values, vectors = np.linalg.eig(hamiltonian)
    stable = values.real < 0.0
    if int(stable.sum()) != n:
        return None
    basis = vectors[:, stable]
    x = np.real(np.linalg.solve(basis[:n].T, basis[n:].T).T)
    return -(x + x.T) / 2.0


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "D"
    lookback = WINDOW + CYCLE
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        estimation = ((len(prices) - 1) // CYCLE) * CYCLE
        if estimation < WINDOW:
            return {}
        recent = prices.iloc[estimation - WINDOW:]
        window = recent.iloc[:WINDOW + 1]
        complete = window.notna().all(axis=0)
        stocks = sorted(t for t in recent.columns if t != SIGNAL and complete[t])
        if len(stocks) <= FACTORS or not complete[SIGNAL]:
            return {}

        closes = window[stocks].to_numpy(dtype=float)
        returns = closes[1:] / closes[:-1] - 1.0
        spy_closes = window[SIGNAL].to_numpy(dtype=float)
        spy = spy_closes[1:] / spy_closes[:-1] - 1.0

        # Eigenportfolios of the correlation matrix.
        std = returns.std(axis=0, ddof=1)
        moving = std > 0.0
        if not moving.all():
            stocks = [t for t, keep in zip(stocks, moving) if keep]
            returns, std = returns[:, moving], std[moving]
        if len(stocks) <= FACTORS:
            return {}
        scaled = (returns - returns.mean(axis=0)) / std
        _, vectors = np.linalg.eigh(scaled.T @ scaled / (WINDOW - 1))
        ports = vectors[:, ::-1][:, :FACTORS] / std[:, None]
        first_sum = ports[:, 0].sum()
        if first_sum == 0.0:
            return {}
        ports[:, 0] = ports[:, 0] / first_sum

        # Survivorship adjustment, factor regressions and spreads.
        spy_design = np.column_stack([np.ones(WINDOW), spy])
        alpha = np.linalg.lstsq(spy_design, returns @ ports[:, 0], rcond=None)[0][0]
        adjusted = returns - alpha
        design = np.column_stack([np.ones(WINDOW), adjusted @ ports])
        coef = np.linalg.lstsq(design, adjusted, rcond=None)[0]
        resid = adjusted - design @ coef
        spread = np.cumsum(resid, axis=0)

        # Co-integrated stocks, fastest mean reversion first (ties by ticker).
        rho = _lag_correlation(spread)
        passing = np.flatnonzero((_adf_t(spread) < ADF_CRITICAL) & (rho > 0.0) & (rho < 1.0))
        speed = -ANNUAL * np.log(rho[passing])
        order = np.argsort(-speed, kind="stable")[:MAX_STOCKS]
        chosen, delta = passing[order], speed[order]
        if len(chosen) <= FACTORS:
            return {}

        # Parameters of the selected stocks.
        intercept = coef[0, chosen]
        beta = coef[1:, chosen].T
        theta = spread[:, chosen].mean(axis=0)
        sigma = _ledoit_wolf(resid[:, chosen])
        first_drift = ANNUAL * spy.mean()
        m = ANNUAL * intercept + beta[:, 0] * first_drift + delta * theta - RATE

        # Factor-neutral optimal control solution.
        kappa = GAMMA / (1.0 - GAMMA)
        d_mat = np.diag(delta)
        try:
            inv_sigma = np.linalg.inv(sigma)
            load = inv_sigma @ beta
            a_mat = inv_sigma - load @ np.linalg.solve(beta.T @ load, load.T)
            a_mat = (a_mat + a_mat.T) / 2.0
            q = sigma + kappa * sigma @ a_mat @ sigma
            m_mat = d_mat + kappa * sigma @ a_mat @ d_mat
            w = -kappa * d_mat @ a_mat @ d_mat
            c_mat = _riccati(q, m_mat, (w + w.T) / 2.0)
            if c_mat is None:
                return {}
            rhs = c_mat @ d_mat @ theta + kappa * (c_mat @ sigma - d_mat) @ a_mat @ m
            b = np.linalg.solve(m_mat.T - c_mat @ q, rhs)
        except np.linalg.LinAlgError:
            return {}

        # Today's spread: estimation-date value plus the later residuals.
        later = recent.iloc[WINDOW:][stocks].ffill().to_numpy(dtype=float)
        later_adjusted = later[1:] / later[:-1] - 1.0 - alpha
        later_resid = later_adjusted[:, chosen] - intercept - (later_adjusted @ ports) @ beta.T
        z = spread[-1, chosen] + later_resid.sum(axis=0)

        pi = a_mat @ (m - delta * z + sigma @ (b + c_mat @ z)) / (1.0 - GAMMA)
        if not np.isfinite(pi).all():
            return {}
        gross = float(np.abs(pi).sum())
        if gross > MAX_GROSS:
            pi = pi * (MAX_GROSS / gross) * (1.0 - 1e-12)  # the last factor only guards rounding

        today = recent.iloc[-1]
        return {stocks[i]: float(weight) for i, weight in zip(chosen, pi) if np.isfinite(today[stocks[i]])}
