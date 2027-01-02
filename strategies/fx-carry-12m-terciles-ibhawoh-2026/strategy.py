"""Currency carry terciles with twelve-month holding.

Paper: Ibhawoh, E. J. (2026), "Countries Are Not Risk Factors: Frontier Valuation
Without a Country Premium", Zenodo. doi:10.5281/zenodo.25814427

Rules (meta.json "rules"):
1. Universe: the nine G10 currencies other than the US dollar (EUR, GBP, AUD,
   NZD, JPY, CHF, CAD, NOK, SEK), each measured and held against the dollar. A
   long position in a currency means buying it and selling dollars, so for pairs
   quoted as USD_XXX the pair weight has the opposite sign of the currency weight.
2. At the last session of each month, measure each currency's forward premium as
   its annual interest rate minus the US dollar rate on that day (the pair's rate
   difference, with the sign flipped for USD_XXX pairs). This stands in for the
   twelve-month forward premium.
3. Rank the nine currencies by this premium. That month's cohort is long the top
   third (three currencies, highest premium) and short the bottom third (three
   currencies, lowest premium), with equal weights of +1/3 and -1/3 of NAV. The
   middle three are not held. Ties are broken by the order of the currency list
   in rule 1.
4. Each cohort is held for twelve months. The target portfolio at a month-end is
   the simple average of the twelve cohorts formed at that month-end and the
   eleven before it, so each cohort carries one twelfth of the capital.
5. Rebalance monthly to these net weights, without rescaling after offsetting
   positions net out; gross exposure is at most 2. No filters, stops or
   volatility scaling are used.

Implementation notes
* No state is kept: all twelve cohorts are rebuilt at each decision from
  ctx.carry_history, using the last session of the current month and of each of
  the 11 calendar months before it. The rate on a formation day is the last one
  available on or before that day.
* The engine's one forced initial decision is not a month-end; there the decision
  date stands in for the current month's last session.
* Ties: of two currencies with the same premium, the one listed earlier in rule 1
  ranks higher.
* A currency with no rate on a formation date is left out of that cohort, which
  then holds floor(n/3) currencies per side, equally weighted so that each side
  still totals 100% of the cohort.
* Nothing is held until all twelve cohorts can be formed.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

# In the order of the currency list in rule 1 (used to break ties).
PAIRS = ["EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD", "USD_JPY", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK"]
# +1 where the currency is the base of the pair, -1 where the dollar is.
SIGNS = np.array([1.0, 1.0, 1.0, 1.0, -1.0, -1.0, -1.0, -1.0, -1.0])
COHORTS = 12
# A side of a cohort is split among 1, 2 or 3 currencies; counting in sixths keeps the sums exact.
UNITS = 6


class Strategy(BaseStrategy):
    universe = list(PAIRS)
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if ctx.carry_history is None:
            return {}
        rates = ctx.carry_history.reindex(columns=PAIRS).loc[:ctx.date].ffill()
        # tail(1) keeps the whole last row of each month, missing values included.
        formation = rates.groupby(rates.index.to_period("M")).tail(1).iloc[-COHORTS:]
        if len(formation) < COHORTS:
            return {}

        units = np.zeros(len(PAIRS))
        for premium in formation.to_numpy(dtype=float) * SIGNS:
            known = np.flatnonzero(np.isfinite(premium))
            names = len(known) // 3
            if names == 0:
                return {}
            ranked = known[np.argsort(-premium[known], kind="stable")]
            units[ranked[:names]] += UNITS // names
            units[ranked[-names:]] -= UNITS // names

        currency_weights = units / (UNITS * COHORTS)
        return {pair: float(weight * sign) for pair, weight, sign in zip(PAIRS, currency_weights, SIGNS)}
