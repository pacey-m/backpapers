"""Technology-beta sort across futures markets.

Paper: Arfinto, E. D. (2026), "A Technology Factor in the Indonesian Cross
Section: Sector Return, Beta Compression and the Price of Technology Risk, 2010
to 2025", Prosiding Seminar Nasional Forum Manajemen Indonesia 4.
doi:10.47747/snfmi.v4i1.3843
(The futures version is our own extension of the paper's sort.)

Rules (meta.json "rules"):
1. Rebalance on the last session of each month. The 18 tradable futures are ZN=F,
   ZB=F, CL=F, NG=F, GC=F, SI=F, HG=F, ZC=F, ZS=F, ZW=F, LE=F, HE=F, 6E=F, 6J=F,
   6B=F, 6A=F, 6C=F and 6S=F. ES=F and NQ=F are signal inputs only and always
   have weight 0.
2. Take each series' month-end close (the last available close in each calendar
   month, including the decision date for the current month) and compute simple
   monthly returns from consecutive month-end closes of the back-adjusted prices.
3. Define the market factor as the monthly return of ES=F, and the technology
   factor as the monthly return of NQ=F minus the monthly return of ES=F.
4. For each tradable future, take the most recent 32 months (or fewer if not
   available) in which the future, ES=F and NQ=F all have a monthly return. A
   future needs at least 24 such months to be eligible.
5. For each eligible future, run an ordinary least squares regression of its
   monthly return on an intercept, the market factor and the technology factor.
   Its technology beta is the slope on the technology factor.
6. Rank the eligible futures by technology beta. Let k be the number of eligible
   futures divided by 3, rounded down (6 when all 18 are eligible).
7. Go long the k futures with the lowest technology beta, each with weight +1/k,
   and short the k futures with the highest technology beta, each with weight
   -1/k. This gives 100% long and 100% short notional exposure.
8. All other futures have weight 0. If fewer than 6 futures are eligible, hold
   nothing. Positions are held until the next month-end.

Implementation notes
* A month with no price for a series stays missing (no forward fill), so the
  returns that need it are missing too.
* lookback = 700 sessions covers the 33 month-end closes needed for 32 returns.
* The engine's one forced initial decision is not a month-end; there the latest
  close stands in for the current month's month-end close.
* Ties in beta keep the order of the instrument list (stable sort).
* Weights are scaled by 0.999999 so that rounding cannot push gross exposure
  above the engine's limit of 2.
* A future whose regression is rank deficient has no defined beta and is treated
  as not eligible.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TRADABLE = [
    "ZN=F", "ZB=F", "CL=F", "NG=F", "GC=F", "SI=F", "HG=F", "ZC=F", "ZS=F",
    "ZW=F", "LE=F", "HE=F", "6E=F", "6J=F", "6B=F", "6A=F", "6C=F", "6S=F",
]
MARKET = "ES=F"
TECH = "NQ=F"
MAX_MONTHS = 32
MIN_MONTHS = 24
MIN_ELIGIBLE = 6
GROUPS = 3
GROSS_GUARD = 0.999999


class Strategy(BaseStrategy):
    universe = TRADABLE + [MARKET, TECH]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        returns = month_end / month_end.shift(1) - 1.0
        returns = returns.replace([np.inf, -np.inf], np.nan)
        market = returns[MARKET]
        technology = returns[TECH] - returns[MARKET]

        betas: dict[str, float] = {}
        for ticker in TRADABLE:
            sample = pd.DataFrame(
                {"asset": returns[ticker], "market": market, "technology": technology}
            ).dropna().iloc[-MAX_MONTHS:]
            if len(sample) < MIN_MONTHS:
                continue
            design = np.column_stack(
                [
                    np.ones(len(sample)),
                    sample["market"].to_numpy(dtype=float),
                    sample["technology"].to_numpy(dtype=float),
                ]
            )
            coef, _, rank, _ = np.linalg.lstsq(
                design, sample["asset"].to_numpy(dtype=float), rcond=None
            )
            if rank < design.shape[1] or not np.isfinite(coef[2]):
                continue
            betas[ticker] = float(coef[2])

        target = {ticker: 0.0 for ticker in self.universe}
        if len(betas) < MIN_ELIGIBLE:
            return target

        ranked = sorted(betas, key=lambda ticker: betas[ticker])
        k = len(ranked) // GROUPS
        size = GROSS_GUARD / k
        for ticker in ranked[:k]:
            target[ticker] = size
        for ticker in ranked[-k:]:
            target[ticker] = -size
        return target
