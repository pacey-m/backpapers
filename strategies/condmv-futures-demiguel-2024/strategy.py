"""Volatility-conditional market and momentum factor portfolio on futures.

Paper: DeMiguel, V., Martín-Utrera, A. and Uppal, R. (2024), "A Multifactor
Perspective on Volatility-Managed Portfolios", The Journal of Finance.
doi:10.1111/jofi.13395

Rules (meta.json "rules"):
1. At the last session of each month, take month-end values of the back-adjusted
   price index of each of the 14 futures from all available history (up to about
   700 sessions). Monthly futures returns are the ratios of consecutive month-end
   values minus one, and are treated as excess returns.
2. Market factor (MKT): a position of +1 in ES=F and zero elsewhere (our choice
   of futures proxy for the equity market).
3. Momentum factor (UMD): at month-end t, rank the 14 futures by their
   cumulative return from month-end t-12 to month-end t-1, skipping the latest
   month. Go long the top 30% (4 markets, each +1/4) and short the bottom 30%
   (4 markets, each -1/4), so each leg is 1 unit of notional. The 30%
   breakpoints, equal weighting within legs and the absence of a size sort are
   our choices.
4. Market volatility sigma_t is the sample standard deviation of the daily
   returns of ES=F within calendar month t. The same sigma_t conditions both
   factors.
5. Each factor's weight is theta_k,t = a_k + b_k / sigma_t, with separate a_k
   and b_k for MKT and UMD. The portfolio's net weight in each future is the sum
   over factors of theta_k,t times that factor's position in the future.
6. Build the estimation sample from all months in the available history for
   which the momentum positions at month-end t and the returns of month t+1 are
   both known. For each, the extended return vector is (MKT, UMD, MKT/sigma_t,
   UMD/sigma_t), where the factor returns are those of month t+1 earned by the
   positions formed at t. The authors use an expanding window of at least 120
   months; we use what the history holds, and require at least 12 observations
   (our choice), otherwise all weights are zero.
7. Choose eta = (a_MKT, a_UMD, b_MKT, b_UMD) to maximise: sample mean of the
   extended returns times eta, minus the average monthly transaction cost, minus
   (5/2) times eta' Sigma eta, where Sigma is the sample covariance matrix of the
   extended returns. All four elements of eta are constrained to be
   non-negative.
8. The transaction cost in the optimisation is computed after netting across
   factors: for each pair of consecutive month-ends in the sample, including the
   step into the current month-end, take for each future |new net weight -
   previous net weight x (1 + that month's return)|. Multiply by a cost of 2
   basis points (our choice), sum over futures and average over the pairs.
9. Apply the estimated eta to the current month-end's momentum positions and
   sigma_t to get the net futures weights. The authors' main portfolio has no
   leverage limit, but the engine allows a sum of absolute weights of at most 2:
   only if the optimised weights exceed it, scale them all down proportionally
   to 2 (our choice of method). Hold until the next month-end. If eta is zero,
   hold nothing.

Implementation notes
* Month-end values are the last close of each calendar month in the window; the
  decision date's close is the current one. (At the engine's forced initial
  decision, which is not a month-end, the latest close and the month to date
  stand in for them.)
* The first formation month is the 13th in the window, so a partial first month
  never enters sigma.
* Momentum ties are broken by instrument list order.
* 1/sigma_t is replaced by q_t = s / sigma_t, with s the median sigma of the
  estimation sample. This only rescales b and leaves the solution unchanged.
* The optimisation is solved by ADMM (auxiliary variable for the cost term and a
  non-negative copy of eta), on variables scaled by the standard deviations of
  the extended returns, starting from zero. Values of eta below 1e-8 are zero.
* The gross limit is applied only to the final netted weights, not inside the
  optimisation. The scaling target is a hair under 2 to absorb rounding.
* lookback = 700 sessions gives roughly 20 observations.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FUTURES = [
    "ES=F", "NQ=F", "ZN=F", "ZB=F", "CL=F", "NG=F", "GC=F",
    "HG=F", "ZC=F", "ZS=F", "6E=F", "6J=F", "6B=F", "6A=F",
]
MARKET = "ES=F"
MOM_LONG_LAG = 12
MOM_SKIP_LAG = 1
LEG_SIZE = 4  # round(0.3 * 14)
MIN_OBS = 12
RISK_AVERSION = 5.0
COST = 0.0002
MAX_GROSS = 2.0
MAX_ITER = 20000
TOL = 1e-10
ZERO_ETA = 1e-8


def _momentum_positions(values: np.ndarray, t: int) -> np.ndarray:
    """UMD positions formed at month-end row t."""
    past = values[t - MOM_SKIP_LAG] / values[t - MOM_LONG_LAG] - 1.0
    order = np.argsort(-past, kind="stable")
    positions = np.zeros(len(past))
    positions[order[:LEG_SIZE]] = 1.0 / LEG_SIZE
    positions[order[-LEG_SIZE:]] = -1.0 / LEG_SIZE
    return positions


def _solve(mu: np.ndarray, cov: np.ndarray, trades: np.ndarray, penalty: float) -> np.ndarray:
    """Maximise mu'eta - penalty * |trades @ eta|_1 - (5/2) eta'cov eta, eta >= 0."""
    n = len(mu)
    scale = np.sqrt(np.diag(cov))
    if not np.all(scale > 0.0):
        return np.zeros(n)

    # Work in x = scale * eta, which keeps the problem well conditioned.
    hessian = RISK_AVERSION * cov / np.outer(scale, scale)
    linear = mu / scale
    matrix = trades / scale

    gram = matrix.T @ matrix
    rho_z = float(np.trace(hessian) / np.trace(gram))
    rho_v = float(np.trace(hessian) / n)
    inverse = np.linalg.inv(hessian + rho_z * gram + rho_v * np.eye(n))

    z = np.zeros(len(matrix))  # copy of matrix @ x (the trades)
    u = np.zeros(len(matrix))
    v = np.zeros(n)            # non-negative copy of x
    y = np.zeros(n)
    for _ in range(MAX_ITER):
        x = inverse @ (linear + rho_z * (matrix.T @ (z - u)) + rho_v * (v - y))
        fitted = matrix @ x
        shifted = fitted + u
        z_new = np.sign(shifted) * np.maximum(np.abs(shifted) - penalty / rho_z, 0.0)
        v_new = np.maximum(x + y, 0.0)
        u = u + fitted - z_new
        y = y + x - v_new
        primal = max(np.abs(fitted - z_new).max(), np.abs(x - v_new).max())
        dual = np.abs(rho_z * (matrix.T @ (z_new - z)) + rho_v * (v_new - v)).max()
        z, v = z_new, v_new
        if primal < TOL and dual < TOL:
            break

    eta = v / scale
    return np.where(eta > ZERO_ETA, eta, 0.0)


class Strategy(BaseStrategy):
    universe = FUTURES
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {ticker: 0.0 for ticker in self.universe}

        months = prices.index.to_period("M")
        values = prices[self.universe].groupby(months).last().to_numpy(dtype=float)
        current = len(values) - 1
        n_obs = current - MOM_LONG_LAG
        if n_obs < MIN_OBS:
            return flat

        # Formation month-ends: every one in the sample plus the current one.
        sigma = prices[MARKET].pct_change().groupby(months).std(ddof=1)
        sigma = sigma.to_numpy(dtype=float)[MOM_LONG_LAG:]
        if not np.all(np.isfinite(sigma) & (sigma > 0.0)):
            return flat
        q = float(np.median(sigma[:-1])) / sigma

        umd = np.array(
            [_momentum_positions(values, t) for t in range(MOM_LONG_LAG, current + 1)]
        )
        market = self.universe.index(MARKET)
        mkt = np.zeros_like(umd)
        mkt[:, market] = 1.0

        # Returns of month t+1 for each formation month t in the sample.
        next_returns = values[MOM_LONG_LAG + 1:] / values[MOM_LONG_LAG:-1] - 1.0

        mkt_return = next_returns[:, market]
        umd_return = (umd[:-1] * next_returns).sum(axis=1)
        extended = np.column_stack(
            [mkt_return, umd_return, q[:-1] * mkt_return, q[:-1] * umd_return]
        )
        mu = extended.mean(axis=0)
        cov = np.cov(extended, rowvar=False, ddof=1)

        # Net positions per unit of each eta element: (dates, futures, 4).
        exposure = np.stack([mkt, umd, q[:, None] * mkt, q[:, None] * umd], axis=2)
        drifted = exposure[:-1] * (1.0 + next_returns)[:, :, None]
        trades = (exposure[1:] - drifted).reshape(-1, 4)

        eta = _solve(mu, cov, trades, COST / n_obs)
        if not np.any(eta > 0.0):
            return flat

        net = exposure[-1] @ eta
        gross = float(np.abs(net).sum())
        if gross > MAX_GROSS:
            net = net * ((MAX_GROSS - 1e-9) / gross)
        return {ticker: float(weight) for ticker, weight in zip(self.universe, net)}
