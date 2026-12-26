"""Minimum-variance stock portfolio with a sector-block factor covariance.

Paper: Fan, J., Furger, A. and Xiu, D. (2016), "Incorporating Global Industrial
Classification Standard Into Portfolio Allocation: A Simple Factor-Based Large
Covariance Matrix Estimator With High-Frequency Data", Journal of Business and
Economic Statistics. doi:10.1080/07350015.2015.1052458

Rules (meta.json "rules"):
1. On the last session of each month, take the S&P 500 members of that date.
   Keep only stocks with a price on each of the last 253 sessions, giving 252
   daily simple returns. Compute the same returns for the factors SPY, XLB, XLE,
   XLF, XLI, XLK, XLP, XLU, XLV and XLY.
2. Assign each stock to one of nine sectors from prices. Regress each stock and
   each sector ETF on SPY (with an intercept) over the 252 days. The stock's
   sector is the sector ETF whose residual has the highest correlation with the
   stock's residual.
3. Regress each stock's returns by ordinary least squares on all ten factors
   together, with an intercept, over the 252 days. Call the loadings B and the
   regression residuals u.
4. Estimate the covariance matrix as B * Cov(factors) * B' + S. S is the sample
   covariance of the residuals with every entry between two stocks in different
   sectors set to zero (entries within a sector, including the variances, are
   kept unchanged).
5. Choose stock weights w that minimise w' * Sigma * w subject to sum(w) = 1 and
   sum(|w|) <= 1.6 (at most 130% long and 30% short). There are no
   expected-return inputs and no per-stock cap.
6. Trade to these weights and hold until the next month-end. SPY and the sector
   ETFs always have zero weight. Stocks that are not eligible have zero weight.
   The portfolio is always invested, so it is never out of the market.

Implementation notes
* Stocks are all price columns other than the ten factor ETFs. Missing prices are
  not filled. Stocks with zero return variance are dropped.
* "Highest correlation" is the signed correlation, not its absolute value. Ties go
  to the first sector ETF in the listed order.
* Both covariances are sample covariances with ddof = 1.
* The optimiser is FISTA with step 1 / (2 * largest eigenvalue of Sigma), started
  from equal weights, for at most 3000 iterations, stopping when the largest
  weight change is below 1e-7.
* Weights below 1e-5 in absolute value are then set to zero, without
  renormalising.
* If fewer than 50 stocks are eligible, nothing is held.
* The engine's forced initial decision is not a month-end; the same calculation
  is applied to the window ending on that date.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "SPY"
SECTORS = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]
FACTORS = [MARKET] + SECTORS
RETURN_DAYS = 252
GROSS_LIMIT = 1.6
MIN_STOCKS = 50
MAX_ITERATIONS = 3000
TOLERANCE = 1e-7
ZERO_WEIGHT = 1e-5


def _simple_returns(values: np.ndarray) -> np.ndarray:
    return values[1:] / values[:-1] - 1.0


def _market_residuals(returns: np.ndarray, market: np.ndarray) -> np.ndarray:
    """Residuals of each column regressed on the market with an intercept."""
    design = np.column_stack([np.ones(len(market)), market])
    coef = np.linalg.lstsq(design, returns, rcond=None)[0]
    return returns - design @ coef


def _unit_columns(values: np.ndarray) -> np.ndarray:
    """Demeaned columns scaled to unit length (a zero column stays zero)."""
    centred = values - values.mean(axis=0)
    norm = np.sqrt((centred ** 2).sum(axis=0))
    return centred / np.where(norm > 0.0, norm, 1.0)


def _project_simplex(x: np.ndarray, total: float) -> np.ndarray:
    """Euclidean projection of x onto {w >= 0, sum(w) = total}."""
    ordered = np.sort(x)[::-1]
    excess = np.cumsum(ordered) - total
    counts = np.arange(1, len(x) + 1)
    last = np.nonzero(ordered - excess / counts > 0.0)[0][-1]
    theta = excess[last] / (last + 1)
    return np.maximum(x - theta, 0.0)


def _project(x: np.ndarray) -> np.ndarray:
    """Euclidean projection of x onto {sum(w) = 1, sum(|w|) <= GROSS_LIMIT}."""
    w = x - (x.sum() - 1.0) / len(x)
    if np.abs(w).sum() <= GROSS_LIMIT:
        return w
    longs = _project_simplex(x, (GROSS_LIMIT + 1.0) / 2.0)
    shorts = _project_simplex(-x, (GROSS_LIMIT - 1.0) / 2.0)
    return longs - shorts


def _min_variance(sigma: np.ndarray) -> np.ndarray | None:
    largest = float(np.linalg.eigvalsh(sigma)[-1])
    if not largest > 0.0:
        return None
    step = 1.0 / (2.0 * largest)
    n = sigma.shape[0]
    w = np.full(n, 1.0 / n)
    point = w
    momentum = 1.0
    for _ in range(MAX_ITERATIONS):
        w_next = _project(point - step * 2.0 * (sigma @ point))
        momentum_next = (1.0 + math.sqrt(1.0 + 4.0 * momentum ** 2)) / 2.0
        point = w_next + (momentum - 1.0) / momentum_next * (w_next - w)
        change = float(np.max(np.abs(w_next - w)))
        w = w_next
        momentum = momentum_next
        if change < TOLERANCE:
            break
    return w


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY", "XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU",
                "XLV", "XLY"]
    rebalance = "M"
    lookback = RETURN_DAYS + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < RETURN_DAYS + 1:
            return {}
        window = prices.iloc[-(RETURN_DAYS + 1):]

        factor_prices = window[FACTORS].to_numpy(dtype=float)
        if not np.isfinite(factor_prices).all():
            return {}
        factors = _simple_returns(factor_prices)

        stocks = sorted(c for c in window.columns if c not in FACTORS)
        complete = window[stocks].notna().all()
        stocks = [s for s in stocks if complete[s]]
        if len(stocks) < MIN_STOCKS:
            return {}
        returns = _simple_returns(window[stocks].to_numpy(dtype=float))
        usable = np.isfinite(returns).all(axis=0) & (np.ptp(returns, axis=0) > 0.0)
        stocks = [s for s, keep in zip(stocks, usable) if keep]
        returns = returns[:, usable]
        if len(stocks) < MIN_STOCKS:
            return {}

        # Sector: highest correlation between market-model residuals.
        market = factors[:, 0]
        stock_resid = _unit_columns(_market_residuals(returns, market))
        sector_resid = _unit_columns(_market_residuals(factors[:, 1:], market))
        sector = np.argmax(stock_resid.T @ sector_resid, axis=1)

        # Ten-factor model with residual covariance kept only within a sector.
        design = np.column_stack([np.ones(RETURN_DAYS), factors])
        coef = np.linalg.lstsq(design, returns, rcond=None)[0]
        loadings = coef[1:].T
        resid = returns - design @ coef
        factor_cov = np.cov(factors, rowvar=False, ddof=1)
        resid_cov = np.cov(resid, rowvar=False, ddof=1)
        same_sector = sector[:, None] == sector[None, :]
        sigma = loadings @ factor_cov @ loadings.T + np.where(same_sector, resid_cov, 0.0)
        sigma = (sigma + sigma.T) / 2.0

        w = _min_variance(sigma)
        if w is None or not np.isfinite(w).all():
            return {}
        return {s: float(x) for s, x in zip(stocks, w) if abs(x) >= ZERO_WEIGHT}
