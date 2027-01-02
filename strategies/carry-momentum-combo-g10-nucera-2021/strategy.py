"""G10 currency carry spread portfolio.

Paper: Nucera, F., Sarno, L. and Zinna, G. (2024), "Currency Risk Premia Redux",
Review of Financial Studies (first public 2021). doi:10.1093/rfs/hhad049

Rules (meta.json "rules"):
1. The universe is the nine G10 currencies other than the US dollar (EUR, GBP,
   AUD, NZD, JPY, CHF, CAD, NOK, SEK), each measured against the dollar. Long a
   currency means a positive weight in XXX_USD pairs and a negative weight in
   USD_XXX pairs.
2. On the last session of each month, each currency's signal is its forward
   premium, taken as its annual interest rate minus the US rate on that date
   (for USD_XXX pairs this is the pair's rate difference with the sign
   reversed).
3. Rank the currencies by the signal from lowest to highest and split them into
   five portfolios, P1 (lowest) to P5 (highest). With nine currencies, P1 holds
   the two lowest and P5 the two highest (our choice). The five in between are
   not held.
4. Hold the high-minus-low spread P5 minus P1 with equal weights inside each
   leg: +50% of NAV in each of the two P5 currencies and -50% in each of the two
   P1 currencies. This is long 100% and short 100%, neutral to the dollar, with
   no other scaling or filter.
5. Hold the positions for one month, then re-rank and reset the weights at the
   next month-end.

Implementation notes
* ctx.carry[pair] is r(base) - r(quote). It is the signal as it stands for
  XXX_USD pairs and is negated for USD_XXX pairs. The portfolio weight is
  flipped the same way (long JPY is a negative USD_JPY weight).
* Ties are broken by the order of the universe list: of two equal signals, the
  currency listed first ranks lower.
* A currency with no rate on the decision date is left out of the ranking. Each
  extreme portfolio still holds two currencies. With fewer than four currencies
  available, all weights are zero.
* The signal needs no price history, so lookback is a single session.
* The engine's forced initial decision, which need not be a month-end, applies
  the same ranking to the rates known on that date.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

LEG_SIZE = 2
LEG_WEIGHT = 0.50
MIN_CURRENCIES = 4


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
        # +1 if a positive pair weight is long the foreign currency, -1 if short.
        direction = {p: -1.0 if p.startswith("USD_") else 1.0 for p in self.universe}

        # Foreign rate minus US rate, in universe order (which breaks ties).
        signal: dict[str, float] = {}
        for pair in self.universe:
            rate_diff = ctx.carry.get(pair)
            if rate_diff is not None and math.isfinite(rate_diff):
                signal[pair] = direction[pair] * float(rate_diff)

        target = {pair: 0.0 for pair in self.universe}
        if len(signal) < MIN_CURRENCIES:
            return target

        ranked = sorted(signal, key=lambda p: signal[p])  # stable, lowest first
        for pair in ranked[:LEG_SIZE]:
            target[pair] = -LEG_WEIGHT * direction[pair]
        for pair in ranked[-LEG_SIZE:]:
            target[pair] = LEG_WEIGHT * direction[pair]
        return target
