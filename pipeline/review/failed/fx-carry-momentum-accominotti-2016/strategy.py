"""G10 currency carry strategy (top 3 / bottom 3 by interest rate vs USD).

Paper: Accominotti, O. and Chambers, D. (2016), "If You're So Smart: John
Maynard Keynes and Currency Speculation in the Interwar Years", The Journal of
Economic History. doi:10.1017/s0022050716000589

Rules (meta.json "rules"):
1. Universe: the nine USD pairs listed; each pair corresponds to one non-USD
   currency against USD.
2. At each month-end, read each pair's annual interest-rate difference (base
   minus quote) on the decision date. Convert it to a signed 'currency rate vs
   USD': for pairs with USD as base (USD_JPY, USD_CHF, USD_CAD, USD_NOK,
   USD_SEK), the foreign currency's rate differential is the negative of the
   pair's difference; for pairs with USD as quote (EUR_USD, GBP_USD, AUD_USD,
   NZD_USD), it is the pair's difference.
3. Rank the nine foreign currencies by this differential. Go long the top 3 and
   short the bottom 3 currencies versus USD; the middle 3 get zero weight.
4. Express the position through pair weights: long a currency means +weight on
   a pair where it is the base and -weight on a pair where it is the quote (USD
   base), and vice versa for short. Each of the 6 selected pairs has absolute
   weight 1/6 (total gross 1.0).
5. Hold until the next month-end rebalance, then recompute.

Implementation notes
* The interest-rate difference is ctx.carry[pair] = r(base) - r(quote), known
  on the decision date. Prices are not used for the signal.
* Ties in the ranking are broken deterministically by pair name (alphabetical).
* Missing data: the rules are silent. Following the engine's forex convention
  ("if ctx.carry lacks a pair the rules need, hold nothing"), the strategy goes
  flat when any of the nine pairs has no finite carry value on the decision
  date. (The extraction notes suggested holding prior weights instead; the
  engine convention was chosen as the simpler, stateless reading.)
* The engine's forced first decision is not a month-end; the same rule is
  applied there.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

USD_QUOTE = ("EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD")
N_SIDE = 3
LEG_WEIGHT = 1.0 / 6.0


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
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        keyed: list[tuple[float, str]] = []
        for pair in self.universe:
            c = ctx.carry.get(pair)
            if c is None:
                return {}
            c = float(c)
            if not math.isfinite(c):
                return {}
            diff = c if pair in USD_QUOTE else -c
            keyed.append((-diff, pair))

        keyed.sort()
        ranked = [pair for _, pair in keyed]
        longs = ranked[:N_SIDE]
        shorts = ranked[-N_SIDE:]

        out: dict[str, float] = {pair: 0.0 for pair in self.universe}
        for pair in longs:
            out[pair] = LEG_WEIGHT if pair in USD_QUOTE else -LEG_WEIGHT
        for pair in shorts:
            out[pair] = -LEG_WEIGHT if pair in USD_QUOTE else LEG_WEIGHT
        return out
