"""Equally weighted dollar carry trades (G10 currencies against the US dollar).

Paper: Burnside, C., Eichenbaum, M., Kleshchelski, I. and Rebelo, S. (2011),
"Do Peso Problems Explain the Returns to the Carry Trade?", Review of Financial
Studies 24(3), 853-891. doi:10.1093/rfs/hhq138

Rules (meta.json "rules"):
1. Trade nine currencies, each separately against the US dollar: EUR, GBP, AUD,
   NZD, JPY, CHF, CAD, NOK and SEK. There is no ranking or sorting of currencies
   against each other.
2. Decide on the last session of each month, using the interest-rate difference
   of each pair known on that date.
3. If a currency's interest rate is strictly above the US rate (it trades at a
   forward discount), buy it against dollars. Otherwise, including when the rates
   are equal, sell it against dollars. For EUR_USD, GBP_USD, AUD_USD and
   NZD_USD, buying the currency is a positive weight and selling it a negative
   one. For USD_JPY, USD_CHF, USD_CAD, USD_NOK and USD_SEK, buying the currency
   is a negative weight and selling it a positive one.
4. Give every currency the same absolute weight, 1/n of NAV, where n is the
   number of currencies with a price and interest-rate data on the decision date
   (normally 9). Gross exposure is therefore 100% of NAV, and the net dollar
   position is whatever the individual signs add up to.
5. Hold the positions for one month and reset all signs and weights at the next
   month-end. There is no option hedge, no filter, no stop and no volatility
   scaling.

Implementation notes
* ctx.carry[pair] is r(base) - r(quote). For X_USD pairs that is the currency's
  rate minus the US rate; for USD_X pairs it is the negative of that.
* A pair with no finite price on the decision date or no finite rate difference
  is left out (weight 0) and does not count towards n.
* The engine's one forced initial decision is not a month-end; the same rule is
  applied to the data known on that date.
* Only the decision date's observation is needed, so lookback = 1.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

QUOTE_SUFFIX = "_USD"  # pairs where the foreign currency is the base


class Strategy(BaseStrategy):
    universe = [
        "EUR_USD",
        "GBP_USD",
        "AUD_USD",
        "NZD_USD",
        "USD_JPY",
        "USD_CHF",
        "USD_CAD",
        "USD_NOK",
        "USD_SEK",
    ]
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices.iloc[-1]
        available = [
            pair
            for pair in self.universe
            if pair in close.index
            and math.isfinite(float(close[pair]))
            and pair in ctx.carry
            and math.isfinite(float(ctx.carry[pair]))
        ]
        if not available:
            return {}

        size = 1.0 / len(available)
        targets: dict[str, float] = {}
        for pair in available:
            foreign_is_base = pair.endswith(QUOTE_SUFFIX)
            carry = float(ctx.carry[pair])
            # Foreign currency's interest rate minus the US rate.
            rate_gap = carry if foreign_is_base else -carry
            # +size buys the foreign currency against dollars, -size sells it.
            currency_position = size if rate_gap > 0.0 else -size
            # In USD_X pairs, buying the foreign currency is a negative weight.
            targets[pair] = currency_position if foreign_is_base else -currency_position
        return targets
