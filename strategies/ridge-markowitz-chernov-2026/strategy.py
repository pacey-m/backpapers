"""Ridge Markowitz portfolio of nonlinear price characteristics.

Paper: Chernov, M., Kelly, B. T., Malamud, S. and Schwab, J. (2026), "The Hidden
Sharpe Ratio", SSRN 7679420. doi:10.2139/ssrn.7679420

Rules (meta.json "rules"):
1. Universe: on each month-end decision date t, take the S&P 500 members whose
   adjusted closes are all present for the latest 253 sessions up to the date
   being evaluated. The portfolio is rebalanced monthly.
2. At any formation date s, compute eight characteristics per stock from closes
   up to s only (P[s-k] is the close k sessions before s): (1) 12-1 month
   momentum P[s-21]/P[s-252]-1; (2) last-month return P[s]/P[s-21]-1; (3) 6-1
   month momentum P[s-21]/P[s-126]-1; (4) standard deviation of the last 63
   daily returns; (5) beta of the last 252 daily returns on the equal-weighted
   average daily return of the eligible stocks; (6) largest daily return in the
   last 21 sessions; (7) 52-week-high ratio P[s] divided by the highest of the
   last 252 closes; (8) same-month-last-year return P[s-231]/P[s-252]-1.
3. Rank each characteristic across eligible stocks (ties get the average rank)
   and map it to x = rank/(N+1) - 0.5, where N is the number of eligible stocks.
4. Build 44 signals per stock: the 8 values of x, the 8 squares x^2, and the 28
   pairwise products x_a*x_b with a<b. Subtract the cross-sectional mean from
   every signal, then divide by the sum of its absolute values. Each signal is
   now a dollar-neutral factor portfolio with gross exposure 1.
5. Factor return history: for every earlier month-end s with 253 sessions of
   closes available, form the 44 factor portfolios at s and compute their daily
   returns (weights held constant, sum of weight times stock daily return) on
   each session after s up to and including the next month-end. A missing stock
   return counts as 0.
6. Use the daily factor returns of the most recent completed months ending at t,
   at most 21 months. If fewer than 9 months are available, hold no positions.
7. Estimate the vector of mean daily factor returns mu and their sample
   covariance matrix S over that window. Set the ridge penalty z = trace(S)/44
   and the factor weights b = (S + z*I)^(-1) * mu, where I is the identity
   matrix. No sign constraints.
8. Form the 44 factor portfolios at t. Each stock's weight is the sum over
   factors of b_k times the stock's weight in factor k.
9. Scale the stock weights so that the sum of absolute weights equals 2 (about
   100% long and 100% short). If all weights are zero, hold cash. Stocks that
   are not eligible get weight 0. Positions are held until the next month-end.

Implementation notes
* lookback = 500 sessions, about the most an index universe allows. A formation
  date needs 253 closes, so the window holds only about 11 completed months of
  factor returns. The 21-month cap in rule 6 is therefore not reached.
* Month-ends are the last session of each calendar month in the window. The
  decision date t is the last row and closes the latest month. (The engine's
  forced initial decision is not a true month-end; t stands in for it.)
* Eligibility is evaluated separately at each formation date, among the columns
  present at t.
* A formation date with fewer than 50 eligible stocks is skipped; at t, such a
  date means cash.
* Standard deviation and covariance use ddof=1. If z is zero or not finite,
  hold cash.
* Gross exposure is scaled to a hair under 2 so that floating-point rounding
  cannot push it over the engine's limit.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

HISTORY = 253
MIN_STOCKS = 50
N_CHARS = 8
N_FACTORS = 44
MIN_MONTHS = 9
MAX_MONTHS = 21
GROSS = 2.0 * (1.0 - 1e-12)


def factor_portfolios(window: np.ndarray) -> np.ndarray:
    """Stocks x 44 factor weights from 253 complete closes (sessions x stocks)."""
    returns = window[1:] / window[:-1] - 1.0
    last = window[252]

    market = returns.mean(axis=1)
    market_dev = market - market.mean()
    market_var = float(market_dev @ market_dev)
    if market_var > 0.0:
        beta = market_dev @ (returns - returns.mean(axis=0)) / market_var
    else:
        beta = np.zeros(window.shape[1])

    characteristics = np.column_stack([
        window[231] / window[0] - 1.0,           # 12-1 month momentum
        last / window[231] - 1.0,                # last-month return
        window[231] / window[126] - 1.0,         # 6-1 month momentum
        returns[-63:].std(axis=0, ddof=1),       # volatility
        beta,
        returns[-21:].max(axis=0),               # largest daily return
        last / window[1:].max(axis=0),           # 52-week-high ratio
        window[21] / window[0] - 1.0,            # same month last year
    ])

    count = window.shape[1]
    ranks = pd.DataFrame(characteristics).rank(method="average").to_numpy()
    x = ranks / (count + 1) - 0.5
    first, second = np.triu_indices(N_CHARS, k=1)
    signals = np.column_stack([x, x ** 2, x[:, first] * x[:, second]])

    signals = signals - signals.mean(axis=0)
    gross = np.abs(signals).sum(axis=0)
    return np.divide(signals, gross, out=np.zeros_like(signals), where=gross > 0.0)


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 500

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        closes = prices.to_numpy(dtype=float)
        rows = closes.shape[0]
        if rows < HISTORY:
            return {}

        eligible_now = np.isfinite(closes[-HISTORY:]).all(axis=0)
        if int(eligible_now.sum()) < MIN_STOCKS:
            return {}

        positions = pd.Series(np.arange(rows), index=prices.index)
        month_ends = positions.groupby(prices.index.to_period("M")).max().to_numpy()

        monthly_returns: list[np.ndarray] = []
        for start, end in zip(month_ends[:-1], month_ends[1:]):
            if start < HISTORY - 1:
                continue
            window = closes[start - HISTORY + 1 : start + 1]
            eligible = np.isfinite(window).all(axis=0)
            if int(eligible.sum()) < MIN_STOCKS:
                continue
            portfolios = factor_portfolios(window[:, eligible])
            held = closes[start : end + 1][:, eligible]
            daily = held[1:] / held[:-1] - 1.0
            daily = np.where(np.isfinite(daily), daily, 0.0)
            monthly_returns.append(daily @ portfolios)

        if len(monthly_returns) < MIN_MONTHS:
            return {}

        factor_returns = np.vstack(monthly_returns[-MAX_MONTHS:])
        mu = factor_returns.mean(axis=0)
        cov = np.cov(factor_returns, rowvar=False, ddof=1)
        penalty = float(np.trace(cov)) / N_FACTORS
        if not np.isfinite(penalty) or penalty <= 0.0:
            return {}
        factor_weights = np.linalg.solve(cov + penalty * np.eye(N_FACTORS), mu)

        current = factor_portfolios(closes[-HISTORY:][:, eligible_now])
        stock_weights = current @ factor_weights
        total = float(np.abs(stock_weights).sum())
        if not np.isfinite(total) or total <= 0.0:
            return {}
        stock_weights = stock_weights * (GROSS / total)

        tickers = prices.columns[eligible_now]
        return {ticker: float(weight) for ticker, weight in zip(tickers, stock_weights)}
