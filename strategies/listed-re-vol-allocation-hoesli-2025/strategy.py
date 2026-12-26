"""Volatility-based tactical allocation across listed real estate sectors.

Paper: Hoesli, M. E. R., Johner, L. and Kraiouchkina, J. (2025), "The
Volatility of Listed Real Estate in Europe and Portfolio Implications", Journal
of Real Estate Research. doi:10.1080/08965803.2024.2447214

Rules (meta.json "rules"):
1. Decide on the last session of each month, using adjusted daily closes of REZ,
   INDS, SRVR and VNQ up to and including that day.
2. For each ETF, take its most recent daily simple returns, up to 500 of them.
   An ETF is eligible only if it has at least 252 daily returns.
3. For each eligible ETF, fit a GARCH(1,1) with variance targeting to the
   demeaned returns r: h(t+1) = (1 - a - b) * V + a * r(t)^2 + b * h(t), where
   V is the sample variance of the same returns and h(1) = V.
4. Choose a and b by Gaussian maximum likelihood over a fixed grid: a from 0.01
   to 0.30 in steps of 0.01 and b from 0.50 to 0.98 in steps of 0.01, keeping
   only pairs with a + b <= 0.995.
5. The volatility forecast sigma of each ETF is the square root of the
   one-step-ahead variance h computed after the latest return.
6. Set each eligible ETF's weight to (1 / sigma) divided by the sum of
   1 / sigma over all eligible ETFs, so the weights are positive and sum to 1.
   Ineligible ETFs get weight 0.
7. Take no action (no position) until all four ETFs are eligible. After that the
   portfolio is always fully invested, with no short positions and no leverage.
   Hold until the next month-end.

Implementation notes
* Returns are computed from each ETF's non-missing closes only.
* V is the sample variance with ddof = 1.
* The fit minimises sum(log h_t + r_t^2 / h_t). Ties go to the first pair in grid
  order (a ascending, then b ascending).
* If any ETF has fewer than 252 returns, all weights are zero. An ETF with zero
  or non-finite variance is treated as ineligible.
* lookback = 501 closes give the 500 returns. The engine's late-start rule waits
  until every ETF has a full lookback, so the backtest may begin later than the
  date on which all four first have 252 returns.
* The engine's one forced initial decision is not a month-end; the same rules
  are applied to the data available then.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MAX_RETURNS = 500
MIN_RETURNS = 252

# Grid in hundredths, so that the a + b <= 0.995 limit is exact.
# Pairs are ordered by a ascending, then b ascending.
GRID = [(i, j) for i in range(1, 31) for j in range(50, 99) if i + j <= 99.5]
A_GRID = np.array([i for i, _ in GRID], dtype=float) / 100.0
B_GRID = np.array([j for _, j in GRID], dtype=float) / 100.0


def garch_sigma(returns: np.ndarray) -> float | None:
    """One-step-ahead GARCH(1,1) volatility, or None if the variance is unusable."""
    demeaned = returns - returns.mean()
    variance = float(np.var(demeaned, ddof=1))
    if not math.isfinite(variance) or variance <= 0.0:
        return None

    intercept = (1.0 - A_GRID - B_GRID) * variance
    h = np.full(len(GRID), variance)
    loss = np.zeros(len(GRID))
    for squared in demeaned ** 2:
        loss += np.log(h) + squared / h
        h = intercept + A_GRID * squared + B_GRID * h

    best = int(np.argmin(loss))
    return math.sqrt(float(h[best]))


class Strategy(BaseStrategy):
    universe = ["REZ", "INDS", "SRVR", "VNQ"]
    rebalance = "M"
    lookback = MAX_RETURNS + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}

        returns = {}
        for ticker in self.universe:
            closes = prices[ticker].dropna()
            daily = closes.pct_change().iloc[1:].iloc[-MAX_RETURNS:]
            if len(daily) < MIN_RETURNS:
                return flat
            returns[ticker] = daily.to_numpy(dtype=float)

        inverse_vol = {}
        for ticker in self.universe:
            sigma = garch_sigma(returns[ticker])
            if sigma is not None and math.isfinite(sigma) and sigma > 0.0:
                inverse_vol[ticker] = 1.0 / sigma

        total = sum(inverse_vol.values())
        if total <= 0.0:
            return flat
        return {t: float(inverse_vol.get(t, 0.0) / total) for t in self.universe}
