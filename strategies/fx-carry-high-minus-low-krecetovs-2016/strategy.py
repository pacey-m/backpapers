"""G10 currency carry: high minus low forward discount.

Paper: Krecetovs, A. (2016), "Essays on empirical asset pricing", PhD thesis,
Spiral (Imperial College London). doi:10.25560/44527

Rules (meta.json "rules"):
1. Universe: the nine non-dollar G10 currencies (EUR, GBP, AUD, NZD, JPY, CHF,
   CAD, NOK, SEK), each measured and traded against the US dollar (our choice:
   these stand in for the paper's 48 developed and emerging currencies).
2. On the last session of each month, compute for each foreign currency its
   annual interest rate minus the US dollar rate on that date. This replaces the
   one-month forward discount, which equals the rate difference under covered
   interest parity.
3. Rank the nine currencies by this difference. The paper forms six
   equal-weighted portfolios from low to high. A sixth of nine currencies is 1.5,
   so the lowest portfolio is the two currencies with the smallest difference and
   the highest portfolio is the two with the largest (our choice).
4. Go long the highest portfolio and short the lowest, as foreign currency
   against the dollar: +50% of NAV in each of the two highest and -50% in each of
   the two lowest (100% long, 100% short). For pairs quoted as USD_XXX, a long
   position in the foreign currency is a negative pair weight and a short
   position is a positive one. The legs are set by rank alone, whatever the sign
   of the rate differences.
5. Rebalance monthly to the new ranking and hold until the next month-end, with
   no filter, stop or volatility scaling. Capital not used is not needed, since
   currency positions require no cash.

Implementation notes
* ctx.carry[pair] is r(base) - r(quote). It is already "foreign minus USD" for
  X_USD pairs and is sign-flipped for USD_X pairs. The pair weight is flipped in
  the same way.
* Ties are broken by the order of the universe list (stable sort).
* A currency without a rate or price on the decision date is left out of the
  ranking; each leg still holds two. With fewer than four available, nothing is
  held.
* The engine's one forced initial decision, which need not be a month-end, is
  ranked on the rates known on that date.
* No price history is needed, so lookback = 1.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

LEG_SIZE = 2
LEG_WEIGHT = 0.50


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
        # +1 if the foreign currency is the base of the pair, -1 if USD is.
        direction = {pair: -1.0 if pair.startswith("USD_") else 1.0 for pair in self.universe}

        differential: dict[str, float] = {}
        for pair in self.universe:
            rate = ctx.carry.get(pair)
            if rate is None or not math.isfinite(rate) or not math.isfinite(close[pair]):
                continue
            differential[pair] = direction[pair] * float(rate)

        target = {pair: 0.0 for pair in self.universe}
        if len(differential) < 2 * LEG_SIZE:
            return target

        ranked = sorted(differential, key=differential.get)  # low to high, stable
        for pair in ranked[:LEG_SIZE]:
            target[pair] = -LEG_WEIGHT * direction[pair]
        for pair in ranked[-LEG_SIZE:]:
            target[pair] = LEG_WEIGHT * direction[pair]
        return target
