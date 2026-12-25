"""Beta-hedged maximum-Sharpe basket of technology-like stocks.

Paper: Vuyyuru, A. (2026), "An Empirical Evaluation of Portfolio Optimisation in
US Technology Equities", SSRN. doi:10.2139/ssrn.7808838

Rules (meta.json "rules"):
1. Decide on the last session of each month. Use the last 253 adjusted daily
   closes, giving 252 daily simple returns ending on the decision date.
2. Eligible stocks are the S&P 500 members on the decision date that have all 253
   closes. XLK and SPY are not eligible stocks.
3. For each eligible stock, compute the Pearson correlation of its 252 daily
   returns with those of XLK. Select the six stocks with the highest correlation
   (ties broken alphabetically by ticker).
4. For the six selected stocks, compute the vector of mean daily returns and the
   sample covariance matrix over the same 252 returns.
5. Choose long-only weights that sum to 1, with no per-stock cap, maximising the
   annualised Sharpe ratio (mean portfolio return divided by its standard
   deviation, times the square root of 252, with a zero risk-free rate).
6. If none of the six stocks has a positive mean return over the window, hold no
   positions at all (no stocks and no SPY) until the next month-end.
7. Compute the basket's beta B as the covariance of the weighted basket's daily
   returns (using the new weights held constant over the 252 returns) with SPY's
   daily returns, divided by the variance of SPY's daily returns.
8. Set the scale k = min(1, 2 / (1 + |B|)) so that gross exposure does not exceed
   2. Each selected stock's target weight is k times its optimised weight, and
   SPY's target weight is -k times B.
9. All other stocks and XLK have zero weight, and unused capital stays in cash.
   Positions are reset to target at each month-end.

Implementation notes
* The maximum-Sharpe problem is solved exactly by enumerating all 63 non-empty
  subsets of the six stocks. For a subset S, z = pinv(Sigma_S) mu_S; the subset
  is feasible only if every element of z is strictly positive, and then
  w = z / sum(z). The feasible subset with the highest Sharpe ratio wins.
* If XLK or SPY lacks the full window, or fewer than six stocks are eligible (with
  a defined correlation), nothing is held.
* When k < 1 it is multiplied by 0.9999, so that floating-point error cannot push
  gross exposure above 2.
* The engine's forced first decision (not a month-end) is treated like any other.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW_CLOSES = 253
BASKET_SIZE = 6
SIGNAL_TICKER = "XLK"
HEDGE_TICKER = "SPY"
MAX_GROSS = 2.0
GROSS_GUARD = 0.9999
ANNUALISATION = 252.0


def max_sharpe_weights(mu: np.ndarray, cov: np.ndarray) -> np.ndarray | None:
    """Long-only, fully invested maximum-Sharpe weights by subset enumeration."""
    n = len(mu)
    best_weights = None
    best_sharpe = -math.inf
    for mask in range(1, 2 ** n):
        subset = [i for i in range(n) if (mask >> i) & 1]
        sub_mu = mu[subset]
        sub_cov = cov[np.ix_(subset, subset)]
        z = np.linalg.pinv(sub_cov) @ sub_mu
        if not bool((z > 0.0).all()):
            continue
        w = z / z.sum()
        variance = float(w @ sub_cov @ w)
        if variance <= 0.0:
            continue
        sharpe = float(sub_mu @ w) / math.sqrt(variance) * math.sqrt(ANNUALISATION)
        if sharpe > best_sharpe:
            best_sharpe = sharpe
            best_weights = np.zeros(n)
            best_weights[subset] = w
    return best_weights


class Strategy(BaseStrategy):
    universe = ["SP500", "XLK", "SPY"]
    rebalance = "M"
    lookback = WINDOW_CLOSES

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        window = prices.iloc[-WINDOW_CLOSES:]
        if len(window) < WINDOW_CLOSES:
            return {}
        complete = window.notna().all()
        if not (complete.get(SIGNAL_TICKER, False) and complete.get(HEDGE_TICKER, False)):
            return {}
        eligible = sorted(
            t for t in window.columns
            if complete[t] and t not in (SIGNAL_TICKER, HEDGE_TICKER)
        )
        if len(eligible) < BASKET_SIZE:
            return {}

        columns = eligible + [SIGNAL_TICKER, HEDGE_TICKER]
        closes = window[columns]
        returns = (closes / closes.shift(1) - 1.0).iloc[1:]

        corr = returns[eligible].corrwith(returns[SIGNAL_TICKER]).dropna()
        if len(corr) < BASKET_SIZE:
            return {}
        selected = sorted(corr.index, key=lambda t: (-corr[t], t))[:BASKET_SIZE]

        stock_returns = returns[selected].to_numpy(dtype=float)
        mu = stock_returns.mean(axis=0)
        if not bool((mu > 0.0).any()):
            return {}
        cov = np.cov(stock_returns, rowvar=False, ddof=1)
        optimal = max_sharpe_weights(mu, cov)
        if optimal is None:
            return {}

        basket = stock_returns @ optimal
        hedge = returns[HEDGE_TICKER].to_numpy(dtype=float)
        joint = np.cov(basket, hedge, ddof=1)
        hedge_var = float(joint[1, 1])
        if hedge_var <= 0.0:
            return {}
        beta = float(joint[0, 1]) / hedge_var

        k = min(1.0, MAX_GROSS / (1.0 + abs(beta)))
        if k < 1.0:
            k *= GROSS_GUARD

        target = {t: float(k * w) for t, w in zip(selected, optimal) if w > 0.0}
        target[HEDGE_TICKER] = float(-k * beta)
        return target
