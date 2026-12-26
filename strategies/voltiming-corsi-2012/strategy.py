"""Volatility timing of stock and Treasury bond futures.

Paper: Corsi, F. and Audrino, F. (2012), "Realized Covariance Tick-by-Tick in
Presence of Rounded Time Stamps and General Microstructure Effects", Journal of
Financial Econometrics. doi:10.1093/jjfinec/nbs007

Rules (meta.json "rules"):
1. Trade two markets: ES=F (E-mini S&P 500) and ZB=F (30-year Treasury bond).
   Decide at every daily close.
2. Compute daily simple returns of each future from its back-adjusted closes,
   using only sessions where both have a price.
3. Forecast the 2x2 covariance matrix as an exponentially weighted average of the
   outer products of the last 250 daily return pairs (no mean subtraction): the
   pair k sessions old gets weight 0.94^k (k = 0 for today), the weights are
   normalised to sum to 1, and the result is multiplied by 252 to annualise it.
4. Hold the expected annual excess returns constant at 6% for ES=F and 2% for
   ZB=F (vector mu).
5. Set the weights to w = 0.10 * inverse(S) * mu / sqrt(mu' * inverse(S) * mu),
   where S is the forecast covariance. This gives the highest expected return for
   a forecast portfolio volatility of 10% a year.
6. Weights may be negative. If the sum of absolute weights exceeds 2, scale both
   weights down proportionally so that it equals 2.
7. Weights are notional futures exposure as a fraction of NAV; uninvested
   capital earns nothing.
8. If fewer than 100 return pairs are available, hold no position.

Implementation notes
* Rows where either price is missing are dropped before returns are computed, so
  a return after a gap spans the gap. The most recent min(250, available) return
  pairs are used.
* k counts return pairs back from the latest one (k = 0).
* If S is singular (to numerical precision) or mu' * inverse(S) * mu is not
  positive, both weights are zero.
* New target weights are returned on every session.
* lookback = 260 leaves a few spare rows beyond the 251 prices needed, in case
  some sessions are dropped.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKERS = ["ES=F", "ZB=F"]
EXPECTED_RETURNS = [0.06, 0.02]  # same order as TICKERS
MAX_PAIRS = 250
MIN_PAIRS = 100
DECAY = 0.94
ANNUALISATION = 252.0
TARGET_VOL = 0.10
MAX_GROSS = 2.0
SINGULAR_TOL = 1e-12


class Strategy(BaseStrategy):
    universe = ["ES=F", "ZB=F"]
    rebalance = "D"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in TICKERS}

        both = prices[TICKERS].dropna()
        returns = both.pct_change().iloc[1:].dropna().iloc[-MAX_PAIRS:]
        n_pairs = len(returns)
        if n_pairs < MIN_PAIRS:
            return flat

        values = returns.to_numpy(dtype=float)
        age = np.arange(n_pairs - 1, -1, -1)
        decay = DECAY ** age
        decay = decay / decay.sum()
        cov = (values * decay[:, None]).T @ values * ANNUALISATION

        var_product = float(cov[0, 0] * cov[1, 1])
        determinant = var_product - float(cov[0, 1] * cov[1, 0])
        if not determinant > SINGULAR_TOL * var_product:
            return flat

        mu = np.array(EXPECTED_RETURNS)
        direction = np.linalg.solve(cov, mu)
        quad = float(mu @ direction)
        if not (math.isfinite(quad) and quad > 0.0):
            return flat

        target = TARGET_VOL * direction / math.sqrt(quad)
        gross = float(np.abs(target).sum())
        if gross > MAX_GROSS:
            target = target * (MAX_GROSS / gross)

        return {t: float(w) for t, w in zip(TICKERS, target)}
