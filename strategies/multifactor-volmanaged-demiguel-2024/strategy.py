"""Conditional multifactor volatility-managed portfolio (ETF factor proxies).

Paper: DeMiguel, V., Martin-Utrera, A. and Uppal, R. (2024), "A Multifactor
Perspective on Volatility-Managed Portfolios", The Journal of Finance.
doi:10.1111/jofi.13395

Rules (meta.json "rules"):
1. Factors (ETF proxies), with monthly returns taken from month-end adjusted
   closes: MKT = SPY minus BIL; SMB = IWM minus SPY; HML = IWD minus IWF;
   RMW (also standing in for ROE) = QUAL minus SPY; UMD = MTUM minus SPY. CMA
   and IA have no proxy and are left out. ETF weights per unit of factor weight:
   MKT +1 SPY; SMB +1 IWM, -1 SPY; HML +1 IWD, -1 IWF; RMW +1 QUAL, -1 SPY;
   UMD +1 MTUM, -1 SPY. BIL is never traded.
2. BAB is long SPLV with weight 1/beta_L and short SPHB with weight 1/beta_H.
   Its return for month t+1 is (SPLV - BIL)/beta_L - (SPHB - BIL)/beta_H, with
   the betas known at the end of month t. Each beta is the slope of the ETF's
   daily returns on SPY's over the last 252 sessions up to that month-end (at
   least 126), then shrunk as 0.6*beta + 0.4.
3. sigma_t is the sample standard deviation of SPY's daily returns in month t.
4. Each factor's weight at the end of month t is theta_k,t = a_k + b_k/sigma_t.
   The 12 parameters go with the six unmanaged returns r_k,t+1 and the six
   managed returns r_k,t+1 / sigma_t.
5. At each month-end, re-estimate all parameters on every past pair (month t
   state, month t+1 returns) in the history window of up to about 700 sessions.
   Require at least 18 pairs, otherwise hold no positions.
6. Choose eta = (a, b) to maximise mu'eta - TC(eta) - (gamma/2) eta' Sigma eta,
   gamma = 5, with mu and Sigma the sample mean and covariance of the 12 monthly
   extended factor returns over the estimation pairs.
7. Every a_k and b_k is non-negative.
8. TC(eta) is the average over consecutive months in the window (up to and
   including the current month-end) of the sum over ETFs of
   kappa * |w_t+1 - w_t * (1 + ETF return in month t+1)|, where w_t is the net
   ETF position from all factors together and kappa = 0.0003.
9. Target ETF weights are the sum over factors of theta_k,t times the factor's
   ETF portfolio, using the current month's sigma_t and betas. Factor weights are
   not forced to add to one. If all parameters are zero, hold no positions.
10. Apply the fitted eta to every month-end state in the estimation window and
    the current one, find the largest sum of absolute net ETF weights G, and
    multiply the current target weights by min(1, 2/G).
11. Decide at each month-end and hold until the next one.

Implementation notes
* Month-ends are the last session of each calendar month in the window; the call
  date is the current month-end (also on the engine's forced first decision).
* A month is a usable state only if it has at least 15 daily SPY returns, the
  previous month-end is in the window (the partial first month is dropped) and
  both betas have at least 126 daily returns. A non-positive shrunk beta also
  makes it unusable. If the current month is not usable, nothing is held.
* Each factor return is its ETF portfolio times the ETF returns in excess of BIL,
  which reproduces rules 1 and 2 (BIL cancels in the dollar-neutral spreads).
* For numerical conditioning 1/sigma_t is replaced by s/sigma_t (s = mean sigma_t
  over the window's states, including the current one), and the solver works
  with parameters scaled by each extended return's standard deviation. Both only
  rescale parameters and leave the weights unchanged.
* The convex problem is solved by ADMM with splits z = A*eta (L1 cost, soft
  threshold) and v = eta >= 0 (projection); the non-negative copy v is returned.
* The gross limit is applied with a 1e-9 relative margin against rounding.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TRADED = ["SPY", "IWM", "IWD", "IWF", "QUAL", "MTUM", "SPLV", "SPHB"]
CASH = "BIL"
# MKT, SMB, HML, RMW, UMD; BAB is built per month from the betas.
FIXED_FACTORS = [
    {"SPY": 1.0},
    {"IWM": 1.0, "SPY": -1.0},
    {"IWD": 1.0, "IWF": -1.0},
    {"QUAL": 1.0, "SPY": -1.0},
    {"MTUM": 1.0, "SPY": -1.0},
]
LOW_BETA = "SPLV"
HIGH_BETA = "SPHB"

BETA_WINDOW = 252
MIN_BETA_RETURNS = 126
BETA_SHRINK = 0.6
MIN_MONTH_RETURNS = 15
MIN_PAIRS = 18
GAMMA = 5.0
KAPPA = 0.0003
MAX_GROSS = 2.0

RIDGE = 1e-10
MAX_ITER = 20000
TOL = 1e-10


def _beta(market: np.ndarray, asset: np.ndarray) -> float | None:
    """Shrunk slope of asset returns on market returns, or None if too short."""
    ok = np.isfinite(market) & np.isfinite(asset)
    if int(ok.sum()) < MIN_BETA_RETURNS:
        return None
    x = market[ok] - market[ok].mean()
    y = asset[ok] - asset[ok].mean()
    var = float(x @ x)
    if var <= 0.0:
        return None
    beta = BETA_SHRINK * float(x @ y) / var + (1.0 - BETA_SHRINK)
    return beta if beta > 0.0 else None


def _factor_portfolios(beta_low: float, beta_high: float) -> np.ndarray:
    """ETF weights (rows: TRADED) per unit of each of the six factor weights."""
    portfolios = np.zeros((len(TRADED), len(FIXED_FACTORS) + 1))
    for k, legs in enumerate(FIXED_FACTORS):
        for ticker, weight in legs.items():
            portfolios[TRADED.index(ticker), k] = weight
    portfolios[TRADED.index(LOW_BETA), -1] = 1.0 / beta_low
    portfolios[TRADED.index(HIGH_BETA), -1] = -1.0 / beta_high
    return portfolios


def _solve(mu: np.ndarray, sigma: np.ndarray, costs: np.ndarray) -> np.ndarray:
    """Minimise (GAMMA/2) e'sigma e - mu'e + ||costs e||_1 subject to e >= 0."""
    scale = np.sqrt(np.diag(sigma))
    scale = np.where(scale > 0.0, scale, 1.0)
    hess = GAMMA * sigma / np.outer(scale, scale)
    lin = mu / scale
    a = costs / scale

    n = len(mu)
    ata = a.T @ a
    trace = float(np.trace(ata))
    rho_v = 1.0
    rho_z = float(np.trace(hess)) / trace if trace > 0.0 else 1.0
    inverse = np.linalg.inv(hess + rho_z * ata + (rho_v + RIDGE) * np.eye(n))

    z = np.zeros(a.shape[0])
    u_z = np.zeros(a.shape[0])
    v = np.zeros(n)
    u_v = np.zeros(n)
    for _ in range(MAX_ITER):
        eta = inverse @ (lin + rho_z * (a.T @ (z - u_z)) + rho_v * (v - u_v))
        a_eta = a @ eta
        shifted = a_eta + u_z
        z_new = np.sign(shifted) * np.maximum(np.abs(shifted) - 1.0 / rho_z, 0.0)
        v_new = np.maximum(eta + u_v, 0.0)
        u_z = u_z + a_eta - z_new
        u_v = u_v + eta - v_new
        primal = max(np.abs(a_eta - z_new).max(), np.abs(eta - v_new).max())
        dual = np.abs(rho_z * (a.T @ (z_new - z)) + rho_v * (v_new - v)).max()
        z = z_new
        v = v_new
        if primal < TOL and dual < TOL:
            break
    return v / scale


class Strategy(BaseStrategy):
    universe = ["SPY", "IWM", "IWD", "IWF", "QUAL", "MTUM", "SPLV", "SPHB", "BIL"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        values = prices[TRADED + [CASH]].to_numpy(dtype=float)
        daily = np.full(values.shape, np.nan)
        daily[1:] = values[1:] / values[:-1] - 1.0

        months = prices.index.to_period("M")
        ends = np.flatnonzero(np.append(months[1:] != months[:-1], True))

        spy = TRADED.index("SPY")
        low = TRADED.index(LOW_BETA)
        high = TRADED.index(HIGH_BETA)

        # Usable month-end states: {month number: (sigma, factor portfolios, month returns)}
        states: dict[int, tuple[float, np.ndarray, np.ndarray]] = {}
        for m in range(1, len(ends)):
            start = int(ends[m - 1]) + 1
            end = int(ends[m])
            month_spy = daily[start:end + 1, spy]
            month_spy = month_spy[np.isfinite(month_spy)]
            if len(month_spy) < MIN_MONTH_RETURNS:
                continue
            sigma_t = float(np.std(month_spy, ddof=1))
            first = max(0, end - BETA_WINDOW + 1)
            market = daily[first:end + 1, spy]
            beta_low = _beta(market, daily[first:end + 1, low])
            beta_high = _beta(market, daily[first:end + 1, high])
            month_return = values[end] / values[int(ends[m - 1])] - 1.0
            if (
                sigma_t <= 0.0
                or beta_low is None
                or beta_high is None
                or not np.isfinite(month_return).all()
            ):
                continue
            states[m] = (sigma_t, _factor_portfolios(beta_low, beta_high), month_return)

        current = len(ends) - 1
        pairs = [(m - 1, m) for m in states if m - 1 in states]
        if current not in states or len(pairs) < MIN_PAIRS:
            return {}

        mean_sigma = float(np.mean([state[0] for state in states.values()]))
        # positions[m] maps the 12 parameters to net ETF weights at month-end m.
        positions: dict[int, np.ndarray] = {}
        for m, (sigma_t, portfolios, _) in states.items():
            positions[m] = np.hstack([portfolios, portfolios * (mean_sigma / sigma_t)])

        factor_rows = []
        trade_blocks = []
        for i, j in pairs:
            sigma_t, portfolios, _ = states[i]
            next_return = states[j][2]
            etf_return = next_return[:-1]
            excess = etf_return - next_return[-1]
            factor_return = excess @ portfolios
            factor_rows.append(
                np.concatenate([factor_return, factor_return * (mean_sigma / sigma_t)])
            )
            trade_blocks.append(positions[j] - (1.0 + etf_return)[:, None] * positions[i])

        returns = np.array(factor_rows)
        mu = returns.mean(axis=0)
        cov = np.cov(returns, rowvar=False, ddof=1)
        costs = np.vstack(trade_blocks) * (KAPPA / len(pairs))
        eta = _solve(mu, cov, costs)

        gross = max(float(np.abs(matrix @ eta).sum()) for matrix in positions.values())
        if gross <= 0.0:
            return {}
        shrink = min(1.0, MAX_GROSS * (1.0 - 1e-9) / gross)
        target = (positions[current] @ eta) * shrink
        return {ticker: float(weight) for ticker, weight in zip(TRADED, target)}
