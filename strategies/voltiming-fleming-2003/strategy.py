"""Volatility timing across stock, bond and gold futures.

Paper: Fleming, J., Kirby, C. and Ostdiek, B. (2003), "The economic value of
volatility timing using 'realized' volatility", Journal of Financial Economics
67(3), 473-509. https://doi.org/10.1016/s0304-405x(02)00259-3

Rules (meta.json "rules"):
1. Universe: ES=F (stocks), ZB=F (long Treasury bonds) and GC=F (gold), front
   contracts. The strategy is evaluated at the close of every session.
2. Compute daily simple returns of each future from its back-adjusted closes.
   Use only dates on which all three returns exist, up to and including the
   decision date, and at most the latest 500 of them. If fewer than 250 are
   available, hold no positions.
3. Estimate the daily covariance matrix as an exponentially weighted average of
   the outer products of the return vectors, without subtracting a mean. The
   return k sessions before the decision date (k = 0 for the latest) has weight
   exp(-0.031 * k), and the weights are normalised to sum to 1. Multiply by 252
   to annualise, giving Sigma.
4. Use constant annual expected excess returns that never change: mu = 0.06 for
   ES=F, 0.02 for ZB=F and 0.02 for GC=F.
5. Compute the portfolio with the highest expected return at 10% annual
   volatility: z = inverse(Sigma) * mu, then w = 0.10 * z / sqrt(mu' * z).
   Weights may be negative (short).
6. If the sum of the absolute weights exceeds 2, multiply all weights by 2
   divided by that sum.
7. Set the three futures' notional exposures to w (fractions of NAV),
   rebalancing daily. Capital not used earns nothing.

Implementation notes
* A return is missing if either of its two closes is missing (no forward fill).
  k counts back over the retained return dates, so k = 0 is the latest one.
* z is obtained with np.linalg.solve(Sigma, mu). If the solve fails or mu' z is
  not a positive finite number, the positions are left unchanged.
* Target weights are returned on every session (no rebalancing band).
* lookback = 520 sessions covers the 501 closes needed for 500 returns, with a
  small margin for dates that have to be dropped.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MAX_RETURNS = 500
MIN_RETURNS = 250
DECAY = 0.031
ANNUALISATION = 252.0
EXPECTED_RETURNS = {"ES=F": 0.06, "ZB=F": 0.02, "GC=F": 0.02}
TARGET_VOL = 0.10
MAX_GROSS = 2.0


class Strategy(BaseStrategy):
    universe = ["ES=F", "ZB=F", "GC=F"]
    rebalance = "D"
    lookback = 520

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        closes = prices[self.universe]
        returns = (closes / closes.shift(1) - 1.0).dropna().iloc[-MAX_RETURNS:]
        count = len(returns)
        if count < MIN_RETURNS:
            return {t: 0.0 for t in self.universe}

        # Rows run oldest to newest, so k runs from count - 1 down to 0.
        k = np.arange(count - 1, -1, -1, dtype=float)
        decay = np.exp(-DECAY * k)
        decay = decay / decay.sum()

        x = returns.to_numpy(dtype=float)
        sigma = ANNUALISATION * (x.T @ (x * decay[:, None]))
        mu = np.array([EXPECTED_RETURNS[t] for t in self.universe])

        try:
            z = np.linalg.solve(sigma, mu)
        except np.linalg.LinAlgError:
            return None
        mu_z = float(mu @ z)
        if not math.isfinite(mu_z) or mu_z <= 0.0:
            return None

        w = TARGET_VOL * z / math.sqrt(mu_z)
        gross = float(np.abs(w).sum())
        if gross > MAX_GROSS:
            w = w * (MAX_GROSS / gross)

        return {t: float(v) for t, v in zip(self.universe, w)}
