"""Mean-variance allocation across long-short risk factors.

Paper: Idzorek, T. M. and Kowara, M. (2013), "Factor-Based Asset Allocation vs.
Asset-Class-Based Asset Allocation", Financial Analysts Journal 69(3).
doi:10.2469/faj.v69.n3.7

Rules (meta.json "rules"):
1. Rebalance on the last session of each month, using adjusted daily closes up
   to and including that date.
2. Define six factor daily returns as the simple return of the long ETF minus
   that of the short ETF: market = SPY - SHY; size = IWM - IWB; value =
   IWD - IWF; term = TLT - SHY; credit = LQD - IEF; mortgage = MBB - IEF.
3. Take the last 504 daily factor returns (505 closes). If fewer are available
   for any of the ten ETFs, hold no positions.
4. Compute the vector mu of mean factor returns times 252 and the sample
   covariance matrix S of the factor returns times 252.
5. Shrink the covariance toward its diagonal: C = 0.9 * S + 0.1 * diag(S).
6. Compute unconstrained mean-variance factor exposures f = C^-1 * mu.
   Exposures may be positive or negative.
7. Scale f so that the predicted annual volatility sqrt(f' C f) equals 10%. If
   the predicted volatility before scaling is zero or not finite, hold no
   positions.
8. Convert factor exposures to ETF weights: each factor adds its exposure to its
   long ETF and subtracts it from its short ETF; net the amounts for ETFs that
   appear in more than one factor (SHY, IEF).
9. If the sum of absolute ETF weights exceeds 2, multiply all weights by 2
   divided by that sum (which lowers volatility below the 10% target).
10. Capital not used by the positions stays in cash. Weights are held until the
    next month-end.

Implementation notes
* Factor order: market, size, value, term, credit, mortgage.
* Only rows with a missing price in any of the ten ETFs are dropped; 504
  complete returns (505 complete closes) are required, so lookback = 505.
* A singular covariance matrix means no positions.
* The volatility scaling is applied before netting, the gross cap after it.
* The engine's one forced initial decision is not a month-end; the same
  calculation is applied there to the closes available on that date.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

# (long ETF, short ETF): market, size, value, term, credit, mortgage
FACTORS = [
    ("SPY", "SHY"),
    ("IWM", "IWB"),
    ("IWD", "IWF"),
    ("TLT", "SHY"),
    ("LQD", "IEF"),
    ("MBB", "IEF"),
]
WINDOW = 504
ANNUALISATION = 252.0
SHRINKAGE = 0.10
TARGET_VOL = 0.10
MAX_GROSS = 2.0


class Strategy(BaseStrategy):
    universe = ["SPY", "SHY", "IWM", "IWB", "IWD", "IWF", "TLT", "IEF", "LQD", "MBB"]
    rebalance = "M"
    lookback = WINDOW + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        closes = prices[self.universe].dropna()
        if len(closes) < WINDOW + 1:
            return {}

        returns = closes.iloc[-(WINDOW + 1):].pct_change().iloc[1:]
        factors = np.column_stack(
            [(returns[long] - returns[short]).to_numpy() for long, short in FACTORS]
        )

        mu = factors.mean(axis=0) * ANNUALISATION
        sample_cov = np.cov(factors, rowvar=False, ddof=1) * ANNUALISATION
        cov = (1.0 - SHRINKAGE) * sample_cov + SHRINKAGE * np.diag(np.diag(sample_cov))

        try:
            exposures = np.linalg.solve(cov, mu)
        except np.linalg.LinAlgError:
            return {}

        variance = float(exposures @ cov @ exposures)
        if not math.isfinite(variance) or variance <= 0.0:
            return {}
        exposures = exposures * (TARGET_VOL / math.sqrt(variance))

        weights = {ticker: 0.0 for ticker in self.universe}
        for (long, short), exposure in zip(FACTORS, exposures):
            weights[long] += float(exposure)
            weights[short] -= float(exposure)

        gross = sum(abs(w) for w in weights.values())
        if not math.isfinite(gross):
            return {}
        if gross > MAX_GROSS:
            weights = {t: w * MAX_GROSS / gross for t, w in weights.items()}
        return weights
