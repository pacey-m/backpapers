"""Multi-asset mean-variance portfolio with real estate, commodities and gold.

Paper: Sa-Aadu, J., Shilling, J. D. and Tiwari, A. (2010), "On the Portfolio
Properties of Real Estate in Good Times and Bad Times", Real Estate Economics.
doi:10.1111/j.1540-6229.2010.00276.x

Rules (meta.json "rules"):
1. Decide on the last session of each month. The traded assets are SPY, IWM,
   EFA, EEM, IEF, LQD, HYG, VNQ, DBC and GLD. SHY is only used to measure the
   cash rate and always has weight 0.
2. Take the adjusted close on the last session of each calendar month, using the
   31 most recent month-ends including the decision date, and compute 30 simple
   monthly returns for each of the 11 ETFs.
3. For each traded asset, the monthly excess return is its return minus SHY's
   return in the same month. Compute the vector of mean excess returns mu and the
   sample covariance matrix S (divisor n-1) of the excess returns.
4. Find the long-only maximum Sharpe ratio portfolio: minimise
   0.5*y'Sy - mu'y subject to every y >= 0, then set the weights w = y / sum(y).
   There is no per-asset cap, no shorting and no leverage, so the weights sum
   to 1.
5. If no traded asset has a positive mean excess return (so the solution is
   y = 0), hold only cash: all weights are 0.
6. If fewer than 31 month-end closes are available for all 11 ETFs, all weights
   are 0.
7. Rebalance to the new weights every month.

Implementation notes
* A month-end close is the last row of each calendar year-month in the window.
  The current month's group ends on the decision date. The engine's one forced
  initial decision is not a month-end; there the latest close stands in for it.
* Rule 6 is read as: each of the 31 most recent month-end rows must exist and
  have a price for all 11 ETFs.
* The quadratic problem is solved by deterministic coordinate descent from
  y = 0, updating the assets in the listed order. It stops when the largest
  change in a sweep is below 1e-10 * max(1, max y), or after 10,000 sweeps.
* lookback = 660 sessions always spans at least 31 month-ends.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

ASSETS = ["SPY", "IWM", "EFA", "EEM", "IEF", "LQD", "HYG", "VNQ", "DBC", "GLD"]
CASH = "SHY"
MONTH_ENDS = 31
TOLERANCE = 1e-10
MAX_SWEEPS = 10_000


def _solve_nonnegative(mu: np.ndarray, cov: np.ndarray) -> np.ndarray:
    """Minimise 0.5*y'Sy - mu'y subject to y >= 0 by coordinate descent."""
    y = np.zeros(len(mu))
    for _ in range(MAX_SWEEPS):
        largest_change = 0.0
        for i in range(len(mu)):
            variance = float(cov[i, i])
            if variance <= 0.0:
                continue
            others = float(cov[i] @ y) - variance * float(y[i])
            updated = max(0.0, (float(mu[i]) - others) / variance)
            largest_change = max(largest_change, abs(updated - float(y[i])))
            y[i] = updated
        if largest_change < TOLERANCE * max(1.0, float(y.max())):
            break
    return y


class Strategy(BaseStrategy):
    universe = ["SPY", "IWM", "EFA", "EEM", "IEF", "LQD", "HYG", "VNQ", "DBC", "GLD", "SHY"]
    rebalance = "M"
    lookback = 660

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {ticker: 0.0 for ticker in self.universe}

        history = prices[ASSETS + [CASH]]
        month_end = history.groupby(history.index.to_period("M")).tail(1)
        window = month_end.iloc[-MONTH_ENDS:]
        if len(window) < MONTH_ENDS or bool(window.isna().any().any()):
            return flat

        closes = window.to_numpy(dtype=float)
        returns = closes[1:] / closes[:-1] - 1.0
        excess = returns[:, :-1] - returns[:, -1:]
        mu = excess.mean(axis=0)
        if not bool((mu > 0.0).any()):
            return flat
        cov = np.cov(excess, rowvar=False, ddof=1)

        y = _solve_nonnegative(mu, cov)
        total = float(y.sum())
        if not total > 0.0:
            return flat

        result = dict(flat)
        for ticker, value in zip(ASSETS, y):
            result[ticker] = float(value) / total
        return result
