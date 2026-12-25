"""G10 short-rate currency carry (term-structure benchmark).

Paper: Lustig, H. N., Stathopoulos, A. and Verdelhan, A. (2019), "The Term
Structure of Currency Carry Trade Risk Premia", American Economic Review
109(12), 4142-4177. doi:10.1257/aer.20180098

Rules (meta.json "rules"):
1. Universe: nine USD pairs EUR_USD, GBP_USD, AUD_USD, NZD_USD, USD_JPY,
   USD_CHF, USD_CAD, USD_NOK, USD_SEK.
2. At each month-end, read each pair's annual interest-rate difference (base
   rate minus quote rate).
3. Convert it to the foreign currency's rate minus the US rate: for pairs with
   USD as quote (EUR_USD, GBP_USD, AUD_USD, NZD_USD) this is the difference
   itself; for pairs with USD as base (USD_JPY, USD_CHF, USD_CAD, USD_NOK,
   USD_SEK) it is minus the difference.
4. Rank the nine foreign currencies by this carry. Go long the top 3 and short
   the bottom 3 against USD, each at 1/3 of NAV notional (long leg 100%, short
   leg 100%, gross 2).
5. For a pair with USD as quote, a long position in the currency is a positive
   weight in the pair and a short position is a negative weight. For a pair
   with USD as base, it is the reverse: a long currency position is a negative
   weight in the pair.
6. The three middle currencies get weight 0. Hold until the next month-end,
   then re-rank and rebalance.

Implementation notes
* The rate differences come from ``ctx.carry`` (r(base) - r(quote), known on
  the decision date); prices are not used for the signal.
* If any of the nine pairs lacks a finite carry value, the ranking the rules
  need cannot be formed, so the portfolio holds nothing (the contract's
  default for missing carry data). The extraction step suggested keeping the
  current weights instead; we follow the contract's rule.
* Ties in carry are broken deterministically by the universe order.
* The engine's one forced initial decision is not a month-end; the same
  ranking is applied there.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

USD_QUOTE = ["EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD"]
USD_BASE = ["USD_JPY", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK"]
N_LEG = 3
LEG_WEIGHT = 1.0 / 3.0


class Strategy(BaseStrategy):
    universe = USD_QUOTE + USD_BASE
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        foreign_carry: dict[str, float] = {}
        for pair in self.universe:
            diff = ctx.carry.get(pair)
            if diff is None or not math.isfinite(float(diff)):
                return {}
            sign = 1.0 if pair in USD_QUOTE else -1.0
            foreign_carry[pair] = sign * float(diff)

        order = {p: i for i, p in enumerate(self.universe)}
        ranked = sorted(self.universe, key=lambda p: (-foreign_carry[p], order[p]))
        longs = ranked[:N_LEG]
        shorts = ranked[-N_LEG:]

        out: dict[str, float] = {}
        for pair in self.universe:
            pair_sign = 1.0 if pair in USD_QUOTE else -1.0
            if pair in longs:
                out[pair] = float(pair_sign * LEG_WEIGHT)
            elif pair in shorts:
                out[pair] = float(-pair_sign * LEG_WEIGHT)
            else:
                out[pair] = 0.0
        return out
