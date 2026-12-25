"""Price-characteristic forecast long-short (S&P 500, linear ensemble).

Paper: Foley, K., Hartadi, J., Prakash, S., Takkallapalli, C. and Vatsal, S.
(2026), "Reading the News Without Hindsight: NoLBERT Topics and the
Cross-Section of Stock Returns", arXiv:2610.22745.

Rules (meta.json "rules"):
1. Decide on the last session of each month. A cross-section at a month-end s
   contains the S&P 500 members supplied on the current decision date that have
   a complete series of the 253 daily closes ending at s. SPY supplies the market
   returns and is never held.
2. For each stock at month-end s compute seven characteristics. (1) Beta: OLS
   slope (with intercept) of its last 252 daily simple returns on SPY's.
   (2) Idiosyncratic volatility: standard deviation of the residuals of that
   regression. (3) Standard deviation of its last 21 daily returns. (4) Largest
   daily return among the last 21. (5) Momentum: close 21 sessions before s
   divided by the close 251 sessions before s, minus 1. (6) 21-session return:
   close at s divided by the close 21 sessions earlier, minus 1. (7) 5-session
   return: the same over 5 sessions.
3. Within each cross-section, replace every characteristic by its rank across
   stocks (average ranks for ties), scaled linearly so the lowest is -1 and the
   highest is +1.
4. Training data: take the most recent completed month-to-month pairs (s to the
   next month-end, the last one ending on the decision date), up to 12 and at
   least 6. The target of a stock is its return from month-end s to the next
   month-end minus the equal-weighted mean of that return over the stocks in the
   cross-section at s. Stack all pairs into one panel. Characteristics and
   targets use only closes up to the decision date. If fewer than 6 pairs are
   available, hold no positions.
5. Fit three linear models without intercept on the panel (n = number of
   stock-month rows): ordinary least squares; ridge, minimising (1/n) times the
   sum of squared errors plus lambda times the sum of squared coefficients; and
   lasso, minimising (1/(2n)) times the sum of squared errors plus alpha times
   the sum of absolute coefficients.
6. Choose lambda from 25 values spaced evenly in logs from 1e-4 to 10, and alpha
   from 40 values spaced evenly in logs from 1e-6 to 0.1. For each value, fit on
   all training pairs except the latest 3 and measure the mean squared error on
   those latest 3. Keep the largest penalty whose error is within 1e-5 of the
   lowest error. Then refit ridge and lasso with the chosen penalties, and OLS,
   on all training pairs.
7. Forecast every stock in the decision-date cross-section with each of the three
   models. Convert each model's forecasts into percentile ranks across stocks
   (rank divided by the number of stocks, average ranks for ties) and average the
   three with equal weights. Rank this average again into a percentile (ties
   broken by ticker order) to get the final score.
8. Long leg: a stock not already long enters when its final score is above 0.90.
   A stock already long stays while its score is above 0.80 and is sold otherwise.
9. Short leg: a stock not already short enters when its final score is at or
   below 0.10. A stock already short stays while its score is at or below 0.20
   and is covered otherwise.
10. A held stock that is no longer an S&P 500 member or lacks the required
    history is closed.
11. Set the long leg to +100% of NAV split equally among its stocks and the short
    leg to -100% split equally among its stocks (gross exposure 200%, net zero),
    resetting to equal weights every month.

Implementation notes
* Month-ends are the last row of each calendar month in the window. The decision
  date counts as a month-end (this also covers the engine's one forced initial
  decision, which is not a true month-end).
* A month-end is used for training only if at least 100 stocks have the full
  history there and a close at the next month-end. Ranks are taken over the whole
  cross-section at s; stocks without a close at the next month-end are then left
  out of the target mean and the panel. Missing prices are never filled.
* lookback = 500 sessions, the most the engine's index price history allows at
  the start. Because each training month-end needs 253 closes, this window holds
  at most about 11 pairs, so the cap of 12 is normally not reached.
* Lasso: coordinate descent on the Gram matrix X'X/n and X'y/n, warm-started from
  the largest alpha downwards (tolerance 1e-9, at most 1000 sweeps).
* Forecasts and their average are rounded to 12 decimals before ranking, so
  floating-point noise does not break ties.
* Each leg is scaled by 0.99999 so that rounding cannot push gross above 2.
  An empty leg stays at zero.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "SPY"
HISTORY = 253
MAX_PAIRS = 12
MIN_PAIRS = 6
VALIDATION_PAIRS = 3
MIN_STOCKS = 100
RIDGE_GRID = np.geomspace(1e-4, 10.0, 25)
LASSO_GRID = np.geomspace(1e-6, 0.1, 40)[::-1]  # largest first, for warm starts
ERROR_TOLERANCE = 1e-5
LASSO_TOLERANCE = 1e-9
LASSO_MAX_SWEEPS = 1000
ROUND_DECIMALS = 12
LONG_ENTRY = 0.90
LONG_STAY = 0.80
SHORT_ENTRY = 0.10
SHORT_STAY = 0.20
LEG = 0.99999


def _cross_section(
    closes: np.ndarray, market: np.ndarray, s: int
) -> tuple[np.ndarray, np.ndarray] | None:
    """(stock mask, rank-scaled characteristics) at row s, or None if unavailable."""
    block = closes[s - HISTORY + 1 : s + 1]
    index_block = market[s - HISTORY + 1 : s + 1]
    valid = np.isfinite(block).all(axis=0)
    if valid.sum() < 2 or not np.isfinite(index_block).all():
        return None
    block = block[:, valid]
    returns = block[1:] / block[:-1] - 1.0
    market_returns = index_block[1:] / index_block[:-1] - 1.0

    market_dev = market_returns - market_returns.mean()
    market_ss = float(market_dev @ market_dev)
    if market_ss <= 0.0:
        return None
    stock_dev = returns - returns.mean(axis=0)
    beta = market_dev @ stock_dev / market_ss
    residuals = stock_dev - np.outer(market_dev, beta)

    raw = np.column_stack(
        [
            beta,
            residuals.std(axis=0, ddof=1),
            returns[-21:].std(axis=0, ddof=1),
            returns[-21:].max(axis=0),
            block[-22] / block[-252] - 1.0,
            block[-1] / block[-22] - 1.0,
            block[-1] / block[-6] - 1.0,
        ]
    )
    ranks = pd.DataFrame(raw).rank(method="average").to_numpy()
    lowest = ranks.min(axis=0)
    span = ranks.max(axis=0) - lowest
    scaled = 2.0 * (ranks - lowest) / np.where(span > 0.0, span, 1.0) - 1.0
    return valid, np.where(span > 0.0, scaled, 0.0)


def _ridge(x: np.ndarray, y: np.ndarray, penalty: float) -> np.ndarray:
    gram = x.T @ x + len(y) * penalty * np.eye(x.shape[1])
    return np.linalg.solve(gram, x.T @ y)


def _lasso_path(x: np.ndarray, y: np.ndarray, alphas: np.ndarray) -> list[np.ndarray]:
    """Lasso coefficients for each alpha (given in descending order)."""
    gram = x.T @ x / len(y)
    cross = x.T @ y / len(y)
    beta = np.zeros(x.shape[1])
    path = []
    for alpha in alphas:
        for _ in range(LASSO_MAX_SWEEPS):
            largest_change = 0.0
            for j in range(len(beta)):
                old = float(beta[j])
                new = 0.0
                if gram[j, j] > 0.0:
                    rho = float(cross[j] - gram[j] @ beta + gram[j, j] * old)
                    new = math.copysign(max(abs(rho) - alpha, 0.0), rho) / float(gram[j, j])
                beta[j] = new
                largest_change = max(largest_change, abs(new - old))
            if largest_change < LASSO_TOLERANCE:
                break
        path.append(beta.copy())
    return path


def _fit_models(panel_x: list[np.ndarray], panel_y: list[np.ndarray]) -> np.ndarray:
    """Coefficients of OLS, ridge and lasso, one column each."""
    fit_x = np.vstack(panel_x[:-VALIDATION_PAIRS])
    fit_y = np.concatenate(panel_y[:-VALIDATION_PAIRS])
    val_x = np.vstack(panel_x[-VALIDATION_PAIRS:])
    val_y = np.concatenate(panel_y[-VALIDATION_PAIRS:])
    all_x = np.vstack(panel_x)
    all_y = np.concatenate(panel_y)

    ridge_errors = np.array(
        [np.mean((val_y - val_x @ _ridge(fit_x, fit_y, lam)) ** 2) for lam in RIDGE_GRID]
    )
    ridge_penalty = float(RIDGE_GRID[ridge_errors <= ridge_errors.min() + ERROR_TOLERANCE].max())

    lasso_errors = np.array(
        [np.mean((val_y - val_x @ b) ** 2) for b in _lasso_path(fit_x, fit_y, LASSO_GRID)]
    )
    # The grid is descending, so the first qualifying alpha is the largest.
    chosen = int(np.flatnonzero(lasso_errors <= lasso_errors.min() + ERROR_TOLERANCE)[0])

    ols = np.linalg.lstsq(all_x, all_y, rcond=None)[0]
    ridge = _ridge(all_x, all_y, ridge_penalty)
    lasso = _lasso_path(all_x, all_y, LASSO_GRID[: chosen + 1])[-1]
    return np.column_stack([ols, ridge, lasso])


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = 500

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if MARKET not in prices.columns or len(prices) < HISTORY:
            return {}
        stocks = sorted(t for t in prices.columns if t != MARKET)
        closes = prices[stocks].to_numpy(dtype=float)
        market = prices[MARKET].to_numpy(dtype=float)
        month_ends = np.flatnonzero(~prices.index.to_period("M").duplicated(keep="last"))

        panel_x: list[np.ndarray] = []
        panel_y: list[np.ndarray] = []
        for i in range(len(month_ends) - 2, -1, -1):
            s, e = int(month_ends[i]), int(month_ends[i + 1])
            if s < HISTORY - 1 or len(panel_x) == MAX_PAIRS:
                break
            section = _cross_section(closes, market, s)
            if section is None:
                continue
            valid, features = section
            forward = closes[e, valid] / closes[s, valid] - 1.0
            has_target = np.isfinite(forward)
            if has_target.sum() < MIN_STOCKS:
                continue
            panel_x.append(features[has_target])
            panel_y.append(forward[has_target] - forward[has_target].mean())
        if len(panel_x) < MIN_PAIRS:
            return {}
        panel_x.reverse()  # chronological order: the latest pairs come last
        panel_y.reverse()

        current = _cross_section(closes, market, len(prices) - 1)
        if current is None:
            return {}
        valid, features = current
        names = [t for t, ok in zip(stocks, valid) if ok]
        count = len(names)

        forecasts = np.round(features @ _fit_models(panel_x, panel_y), ROUND_DECIMALS)
        percentiles = pd.DataFrame(forecasts, index=names).rank(method="average") / count
        average = percentiles.mean(axis=1).round(ROUND_DECIMALS)
        score = average.rank(method="first") / count  # names are in ticker order

        longs: list[str] = []
        shorts: list[str] = []
        for ticker, value in score.items():
            held = ctx.holdings.get(ticker, 0.0)
            if value > LONG_ENTRY or (held > 0.0 and value > LONG_STAY):
                longs.append(ticker)
            elif value <= SHORT_ENTRY or (held < 0.0 and value <= SHORT_STAY):
                shorts.append(ticker)

        target: dict[str, float] = {}
        for ticker in longs:
            target[ticker] = LEG / len(longs)
        for ticker in shorts:
            target[ticker] = -LEG / len(shorts)
        return target
