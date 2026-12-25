"""EUR-funded G10 carry trade (CEE carry proxy).

Paper: Hoffmann, A. (2012), "Determinants of carry trades in Central and
Eastern Europe", Applied Financial Economics. doi:10.1080/09603107.2012.663470

Rules (meta.json "rules"):
1. Decide at the last session of each month. Pairs are EUR_X for X in USD, GBP,
   CHF, JPY, CAD, AUD, NZD, NOK, SEK. Long EUR_X means long the euro and short X.
2. For each currency X, compute its spread s_X as the interest rate of X minus
   the euro interest rate. Derive it from the engine's annual interest-rate
   difference for the pair, with the sign set so that s_X > 0 means X yields
   more than the euro.
3. Rank the nine currencies X by s_X. Go long currency X (weight -1/6 in the
   pair EUR_X) for the three currencies with the highest s_X, but only if
   s_X > 0.
4. Go short currency X (weight +1/6 in the pair EUR_X) for the three currencies
   with the lowest s_X, but only if s_X < 0.
5. Any slot that fails its sign condition is left in cash. Maximum gross
   exposure is 1.0.
6. Hold the positions until the next month-end rebalance. Weights are fixed at
   1/6 and do not depend on the size of the spread.

Implementation notes
* ctx.carry["EUR_X"] = r(EUR) - r(X), so s_X = -ctx.carry["EUR_X"].
* If any of the nine pairs lacks a finite carry value, the ranking cannot be
  formed and the strategy holds nothing (all weights 0).
* Ties in s_X are broken deterministically by ticker name. With nine pairs the
  top three and bottom three never overlap.
* Prices are not used by the signal; lookback is kept small. The engine's
  forced first decision (not a month-end) applies the same rule.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

N_SIDE = 3
WEIGHT = 1.0 / 6.0


class Strategy(BaseStrategy):
    universe = [
        "EUR_USD",
        "EUR_GBP",
        "EUR_CHF",
        "EUR_JPY",
        "EUR_CAD",
        "EUR_AUD",
        "EUR_NZD",
        "EUR_NOK",
        "EUR_SEK",
    ]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out = {t: 0.0 for t in self.universe}
        spread: dict[str, float] = {}
        for t in self.universe:
            c = ctx.carry.get(t)
            if c is None or not math.isfinite(float(c)):
                return out
            spread[t] = -float(c)

        highest = sorted(self.universe, key=lambda t: (-spread[t], t))[:N_SIDE]
        lowest = sorted(self.universe, key=lambda t: (spread[t], t))[:N_SIDE]

        for t in highest:
            if spread[t] > 0.0:
                out[t] = -WEIGHT
        for t in lowest:
            if spread[t] < 0.0:
                out[t] = WEIGHT
        return out
