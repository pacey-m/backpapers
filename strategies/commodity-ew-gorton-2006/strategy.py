"""Commodity futures basis: long high-basis, short low-basis.

Paper: Gorton, G. and Rouwenhorst, K. G. (2006), "Facts and Fantasies about
Commodity Futures", Financial Analysts Journal 62(2). doi:10.2469/faj.v62.n2.4083

Rules (meta.json "rules"):
1. Universe: the 21 commodity futures listed in instruments, each counted on a
   decision date only if its roll yield is available on that date.
2. Signal: each commodity's basis is its annualised roll yield on the decision
   date, from the front contract against the next contract, (F1 - F2) / F1
   scaled by 365 over the days between the two expiries; positive means
   backwardation.
3. At the last session of each month, rank all available commodities by their
   basis from highest to lowest.
4. Split the ranking into two halves: the High Basis portfolio is the top
   floor(n/2) names and the Low Basis portfolio is the bottom floor(n/2) names;
   with an odd number n, the middle commodity gets zero weight (our choice).
5. Go long the High Basis portfolio with total weight +100% of NAV and short the
   Low Basis portfolio with total weight -100% of NAV, equally weighted within
   each side (each name +1/floor(n/2) or -1/floor(n/2)).
6. Hold for one month, then re-rank and reset both sides to equal weights; there
   is no other filter, stop or volatility scaling.

Implementation notes
* The basis is the engine's annualised roll yield, ctx.carry[ticker]
  (positive = backwardation). The engine defines it as
  (ln F_held - ln F_next) / years between the contracts, where the held contract
  is the one with the most open interest. This stands in for the formula in
  rule 2.
* A commodity whose roll yield is missing or not finite is left out that month.
* Ties in the basis are broken by ticker, in alphabetical order.
* With fewer than two available commodities, every weight is zero.
* Each weight is shrunk by a factor of (1 - 1e-12) so that floating-point
  rounding cannot push gross exposure above 2.
* The engine's one forced initial decision is not a month-end; the same ranking
  is applied there.
* No price history is needed, so lookback = 1.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SIDE_WEIGHT = 1.0
ROUNDING_GUARD = 1.0 - 1e-12


class Strategy(BaseStrategy):
    universe = [
        "CL=F", "HO=F", "RB=F", "NG=F",
        "GC=F", "SI=F", "HG=F", "PL=F", "PA=F",
        "ZC=F", "ZS=F", "ZW=F", "ZM=F", "ZL=F",
        "LE=F", "HE=F", "GF=F",
        "KT=F", "YO=F", "CJ=F", "TT=F",
    ]
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        basis = {
            t: float(ctx.carry[t])
            for t in self.universe
            if t in ctx.carry and math.isfinite(ctx.carry[t])
        }
        ranked = sorted(basis, key=lambda t: (-basis[t], t))
        target = {t: 0.0 for t in self.universe}

        half = len(ranked) // 2
        if half == 0:
            return target

        size = SIDE_WEIGHT / half * ROUNDING_GUARD
        for ticker in ranked[:half]:
            target[ticker] = size
        for ticker in ranked[-half:]:
            target[ticker] = -size
        return target
