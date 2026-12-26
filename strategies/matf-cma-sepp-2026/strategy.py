"""Factor-consistent strategic allocation from multi-asset tradable factors.

Paper: Sepp, A., Hansen, E. H. and Kastenholz, M. A. (2026), "Capital Market
Assumptions and Strategic Asset Allocation Using Multi-Asset Tradable Factors",
The Journal of Portfolio Management. doi:10.3905/jpm.2026.108

Rules (meta.json "rules"):
1. Universe: SPY, EFA, EEM, IEF, TLT, TIP, LQD, HYG, VNQ, GLD and DBC are
   investable. SHY is used only as the cash proxy and always has weight 0.
2. At the last session of each month, take the last 521 daily adjusted closes up
   to and including that date and sample every fifth one counting backwards from
   the decision date (105 prices). This gives 104 non-overlapping 5-session
   simple returns for each ETF.
3. Build five factor return series from these: equity = SPY minus SHY; rates =
   IEF minus SHY; credit = HYG minus IEF; inflation = TIP minus IEF;
   commodities = DBC minus SHY.
4. For each investable ETF, regress its return in excess of SHY on the five
   factors jointly by ordinary least squares with an intercept. Keep the five
   slopes (matrix B) and the variance of the residuals. Discard the intercept,
   so no asset has any alpha.
5. Compute the factor covariance matrix F from the same 104 returns. Annualise F
   and the residual variances by multiplying by 52.
6. Set each factor's annual premium to a declared Sharpe ratio times its
   annualised volatility: equity 0.35, rates 0.20, credit 0.25, inflation 0.15,
   commodities 0.10. These ratios are fixed for the whole backtest.
7. Expected excess returns are mu = B times the factor premia. The covariance
   matrix is Sigma = B F B' + diagonal(residual variances), with 1e-8 added to
   each diagonal element.
8. Choose weights that maximise mu'w subject to: each weight between 0 and 0.25,
   weights summing to 1, and annual volatility sqrt(w' Sigma w) no higher than
   10%.
9. Solve this as maximise mu'w - (g/2) w' Sigma w over the capped, fully invested
   set, and find by bisection the smallest risk aversion g whose solution has
   volatility of at most 10%. If even a very large g cannot reach 10%, hold the
   solution for the largest g (close to minimum variance). If the solution for a
   very small g is already within 10%, hold it.
10. Hold the resulting weights until the next month-end. There is no leverage and
    no short selling. The portfolio is always fully invested, so it has no
    market-timing exit.

Implementation notes
* The residual variances and F both use the sample (n - 1) estimator.
* Solver: projected gradient ascent with step 1 / (g * largest eigenvalue of
  Sigma), starting from equal weights, for at most 2000 iterations. It stops
  earlier only once the iterate no longer changes (largest move below 1e-12).
* The projection onto {0 <= w <= 0.25, sum w = 1} finds the shift tau in
  clip(v - tau, 0, 0.25) exactly, by interpolating between the breakpoints of the
  piecewise-linear sum.
* g is bisected on log10(g) between -2 ("very small") and 4 ("very large") for 40
  steps, keeping the feasible end.
* If fewer than 521 sessions are available, or a sampled price is missing, the
  strategy returns None (no change; all cash before the first allocation).
* The engine's forced initial decision is not a month-end; the same calculation
  is applied to the data up to that date.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

INVESTABLE = ["SPY", "EFA", "EEM", "IEF", "TLT", "TIP", "LQD", "HYG", "VNQ", "GLD", "DBC"]
CASH = "SHY"

WINDOW = 521
STEP = 5
PERIODS_PER_YEAR = 52.0

# Order: equity, rates, credit, inflation, commodities (long leg, short leg).
FACTORS = [("SPY", "SHY"), ("IEF", "SHY"), ("HYG", "IEF"), ("TIP", "IEF"), ("DBC", "SHY")]
SHARPE = np.array([0.35, 0.20, 0.25, 0.15, 0.10])

RIDGE = 1e-8
CAP = 0.25
MAX_VOL = 0.10

LOG_G_MIN = -2.0
LOG_G_MAX = 4.0
BISECTIONS = 40
ITERATIONS = 2000
TOLERANCE = 1e-12


def _project(v: np.ndarray) -> np.ndarray:
    """Euclidean projection onto {0 <= w <= CAP, sum w = 1}."""
    points = np.sort(np.concatenate((v, v - CAP)))
    totals = np.minimum(np.maximum(v[None, :] - points[:, None], 0.0), CAP).sum(axis=1)
    # totals falls as the shift rises, so reverse both for interpolation.
    tau = np.interp(1.0, totals[::-1], points[::-1])
    return np.minimum(np.maximum(v - tau, 0.0), CAP)


def _solve(mu: np.ndarray, sigma: np.ndarray, g: float, largest: float) -> np.ndarray:
    """Maximise mu'w - (g/2) w' sigma w over the capped, fully invested set."""
    step = 1.0 / (g * largest)
    w = np.full(len(mu), 1.0 / len(mu))
    for _ in range(ITERATIONS):
        new = _project(w + step * (mu - g * (sigma @ w)))
        moved = np.abs(new - w).max()
        w = new
        if moved < TOLERANCE:
            break
    return w


def _volatility(w: np.ndarray, sigma: np.ndarray) -> float:
    return float(np.sqrt(w @ sigma @ w))


def _allocate(mu: np.ndarray, sigma: np.ndarray) -> np.ndarray:
    """Solution for the smallest risk aversion that meets the volatility budget."""
    largest = float(np.linalg.eigvalsh(sigma)[-1])

    aggressive = _solve(mu, sigma, 10.0 ** LOG_G_MIN, largest)
    if _volatility(aggressive, sigma) <= MAX_VOL:
        return aggressive

    best = _solve(mu, sigma, 10.0 ** LOG_G_MAX, largest)
    if _volatility(best, sigma) > MAX_VOL:
        return best

    low, high = LOG_G_MIN, LOG_G_MAX
    for _ in range(BISECTIONS):
        mid = 0.5 * (low + high)
        w = _solve(mu, sigma, 10.0 ** mid, largest)
        if _volatility(w, sigma) <= MAX_VOL:
            high, best = mid, w
        else:
            low = mid
    return best


class Strategy(BaseStrategy):
    universe = ["SPY", "EFA", "EEM", "IEF", "TLT", "TIP", "LQD", "HYG", "VNQ", "GLD", "DBC", "SHY"]
    rebalance = "M"
    lookback = WINDOW

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if len(prices) < WINDOW:
            return None
        # Every fifth close counting back from the decision date, in time order.
        sampled = prices[self.universe].iloc[-WINDOW:].iloc[::-STEP].iloc[::-1]
        if sampled.isna().any().any():
            return None
        returns = (sampled / sampled.shift(1) - 1.0).iloc[1:]

        factors = np.column_stack(
            [(returns[long] - returns[short]).to_numpy() for long, short in FACTORS]
        )
        excess = returns[INVESTABLE].sub(returns[CASH], axis=0).to_numpy()

        design = np.column_stack((np.ones(len(factors)), factors))
        coef = np.linalg.lstsq(design, excess, rcond=None)[0]
        loadings = coef[1:].T
        residuals = excess - design @ coef
        residual_var = residuals.var(axis=0, ddof=1) * PERIODS_PER_YEAR

        factor_cov = np.cov(factors, rowvar=False) * PERIODS_PER_YEAR
        premia = SHARPE * np.sqrt(np.diag(factor_cov))

        mu = loadings @ premia
        sigma = loadings @ factor_cov @ loadings.T + np.diag(residual_var + RIDGE)

        allocation = _allocate(mu, sigma)
        target = {ticker: float(w) for ticker, w in zip(INVESTABLE, allocation)}
        target[CASH] = 0.0
        return target
