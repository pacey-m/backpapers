"""Market-hedged minimum-volatility portfolio of technology-like stocks.

Paper: Vuyyuru, A. (2026), "An Empirical Evaluation of Portfolio Optimisation
in US Technology Equities", SSRN. doi:10.2139/ssrn.7808838

Rules (meta.json "rules"):
1. Decide at the last session of each month, using adjusted daily closes up to
   and including that day.
2. Candidates are the S&P 500 members on the decision date that have a valid
   close on each of the last 253 sessions, giving 252 daily simple returns. XLK
   and SPY are never candidates.
3. Technology proxy: for each candidate, compute the Pearson correlation of its
   252 daily returns with XLK's daily returns over the same days. Select the six
   candidates with the highest correlation.
4. Estimate the sample covariance matrix of the six stocks' 252 daily returns.
5. Choose the six weights that minimise portfolio variance, with every weight
   between 0 and 1 and the weights summing to 1 (long-only, fully invested, no
   tighter cap).
6. Market hedge: apply these six weights to the last 252 daily returns to form
   the basket's return series. Estimate its beta to SPY as
   cov(basket, SPY) / var(SPY). Set SPY's weight to minus that beta, limited to
   the range 0 to -1.0.
7. Target weights are the six stock weights (totalling +100% of NAV) and the
   negative SPY weight. All other stocks and XLK have weight 0, and gross
   exposure is at most 200%.
8. If XLK or SPY lacks the required history, or fewer than six candidates
   qualify, hold no positions.

Implementation notes
* A valid close is a finite, positive price. Missing prices are not filled.
* A candidate with constant returns has no defined correlation and does not
  qualify. Correlation ties are broken by ticker name.
* The minimum-variance problem is solved by projected gradient descent onto the
  simplex, starting from equal weights, with step 1 / (2 * largest eigenvalue).
  It stops after 5000 iterations or when no weight changes by 1e-10 or more.
  Weights below 1e-6 are then set to zero and the rest renormalised.
* The hedge is also limited to 2 minus the stocks' total, which only absorbs
  floating-point rounding so that gross exposure never exceeds 200%.
* The engine's one forced initial decision, before the backtest starts, is not a
  month-end; the same calculation is applied to the window ending on that date.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

PROXY = "XLK"
HEDGE = "SPY"
RETURN_DAYS = 252
PRICE_ROWS = RETURN_DAYS + 1
N_STOCKS = 6
MAX_HEDGE = 1.0
MAX_GROSS = 2.0
MAX_ITER = 5000
TOLERANCE = 1e-10
MIN_WEIGHT = 1e-6


def project_to_simplex(v: np.ndarray) -> np.ndarray:
    """Euclidean projection of v onto {w >= 0, sum(w) = 1}."""
    u = np.sort(v)[::-1]
    excess = np.cumsum(u) - 1.0
    counts = np.arange(1, len(v) + 1)
    k = int(np.nonzero(u - excess / counts > 0.0)[0][-1])
    theta = excess[k] / (k + 1)
    return np.maximum(v - theta, 0.0)


def min_variance_weights(cov: np.ndarray) -> np.ndarray:
    """Long-only, fully invested minimum-variance weights."""
    n = cov.shape[0]
    w = np.full(n, 1.0 / n)
    step = 1.0 / (2.0 * float(np.linalg.eigvalsh(cov)[-1]))
    for _ in range(MAX_ITER):
        new_w = project_to_simplex(w - step * 2.0 * (cov @ w))
        change = float(np.max(np.abs(new_w - w)))
        w = new_w
        if change < TOLERANCE:
            break
    w = np.where(w < MIN_WEIGHT, 0.0, w)
    return w / w.sum()


class Strategy(BaseStrategy):
    universe = ["SP500", "XLK", "SPY"]
    rebalance = "M"
    lookback = PRICE_ROWS

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < PRICE_ROWS or PROXY not in prices.columns or HEDGE not in prices.columns:
            return {}

        window = prices.iloc[-PRICE_ROWS:]
        values = window.to_numpy(dtype=float)
        valid = (np.isfinite(values) & (values > 0.0)).all(axis=0)
        column = {name: i for i, name in enumerate(window.columns) if valid[i]}
        if PROXY not in column or HEDGE not in column:
            return {}

        names = sorted(t for t in column if t not in (PROXY, HEDGE))
        if len(names) < N_STOCKS:
            return {}

        closes = values[:, [column[t] for t in names]]
        returns = closes[1:] / closes[:-1] - 1.0
        proxy_close = values[:, column[PROXY]]
        proxy = proxy_close[1:] / proxy_close[:-1] - 1.0
        hedge_close = values[:, column[HEDGE]]
        hedge = hedge_close[1:] / hedge_close[:-1] - 1.0

        # Pearson correlation of every candidate with the technology proxy.
        stock_dev = returns - returns.mean(axis=0)
        proxy_dev = proxy - proxy.mean()
        scale = np.sqrt((stock_dev ** 2).sum(axis=0) * (proxy_dev ** 2).sum())
        ranked = sorted(
            (-float(stock_dev[:, i] @ proxy_dev) / float(scale[i]), name, i)
            for i, name in enumerate(names)
            if scale[i] > 0.0
        )
        if len(ranked) < N_STOCKS:
            return {}
        chosen = ranked[:N_STOCKS]
        basket_returns = returns[:, [i for _, _, i in chosen]]

        stock_weights = min_variance_weights(np.cov(basket_returns, rowvar=False))

        basket = basket_returns @ stock_weights
        joint = np.cov(basket, hedge)
        hedge_var = float(joint[1, 1])
        if hedge_var <= 0.0:
            return {}
        beta = float(joint[0, 1]) / hedge_var

        target = {name: float(w) for (_, name, _), w in zip(chosen, stock_weights) if w > 0.0}
        room = MAX_GROSS - sum(target.values())
        target[HEDGE] = -float(min(max(beta, 0.0), MAX_HEDGE, room))
        return target
