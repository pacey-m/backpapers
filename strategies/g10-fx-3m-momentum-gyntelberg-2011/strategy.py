"""G10 FX 3-month cross-sectional momentum (top 3 / bottom 3 vs USD).

Paper: Gyntelberg, J. and Schrimpf, A. (2011), "FX strategies in periods of
distress", BIS Quarterly Review.

Rules (meta.json "rules"):
1. Universe: nine currencies (EUR, GBP, AUD, NZD, JPY, CHF, CAD, NOK, SEK), each
   measured against USD through its pair: EUR_USD, GBP_USD, AUD_USD, NZD_USD,
   USD_JPY, USD_CHF, USD_CAD, USD_NOK, USD_SEK.
2. On the last session of each month, compute each currency's trailing 3-month
   return against USD using the last 63 weekday closes. For EUR, GBP, AUD and
   NZD this is the pair's return. For JPY, CHF, CAD, NOK and SEK it is the
   negative of the USD_xxx pair's return, i.e. P0/P(t) - 1, so that a currency
   which strengthens has a positive return.
3. Rank the nine currencies by this return. Go long the top 3 and short the
   bottom 3 versus USD, 0.30 of NAV per currency (total gross exposure 1.8).
   The 3 middle currencies get 0.
4. To go long a currency: buy the pair if USD is the quote currency (EUR_USD
   etc.), and short the pair if USD is the base (USD_JPY etc.). To short a
   currency, do the opposite.
5. Hold until the next month-end rebalance, then recompute the ranks and reset
   the weights. The portfolio is always invested in six positions.

Implementation notes
* The 3-month return covers 63 weekday returns ending on the decision date:
  P0 is the close 63 sessions before t (64 rows of prices). If fewer than 64
  rows are available, or any needed price is missing or non-positive, the
  rebalance is skipped (return None, positions unchanged).
* Ties in the ranking are broken deterministically by pair name.
* The return ranks spot moves only; carry is earned by the engine's rollover
  but is not part of the signal, as the rules specify.
* The engine's forced first decision is not a month-end; the rule is applied
  there to the latest close as well.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

LOOKBACK_RETURNS = 63
N_LEGS = 3
LEG_WEIGHT = 0.30
USD_QUOTE = ["EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD"]
USD_BASE = ["USD_JPY", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK"]


class Strategy(BaseStrategy):
    universe = USD_QUOTE + USD_BASE
    rebalance = "M"
    lookback = 70

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if len(prices) < LOOKBACK_RETURNS + 1:
            return None
        start = prices.iloc[-(LOOKBACK_RETURNS + 1)]
        end = prices.iloc[-1]

        returns: dict[str, float] = {}
        for pair in self.universe:
            p0, p1 = float(start[pair]), float(end[pair])
            if not (math.isfinite(p0) and math.isfinite(p1)) or p0 <= 0.0 or p1 <= 0.0:
                return None
            # Currency's return against USD: pair return, or inverse for USD-base pairs.
            returns[pair] = p1 / p0 - 1.0 if pair in USD_QUOTE else p0 / p1 - 1.0

        ranked = sorted(self.universe, key=lambda p: (-returns[p], p))
        out = {pair: 0.0 for pair in self.universe}
        for pair in ranked[:N_LEGS]:
            out[pair] = LEG_WEIGHT if pair in USD_QUOTE else -LEG_WEIGHT
        for pair in ranked[-N_LEGS:]:
            out[pair] = -LEG_WEIGHT if pair in USD_QUOTE else LEG_WEIGHT
        return out
