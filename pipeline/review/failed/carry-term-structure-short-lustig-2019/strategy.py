"""G10 currency carry at the short end (term structure baseline).

Paper: Lustig, H. N., Stathopoulos, A. and Verdelhan, A. (2019), "The Term
Structure of Currency Carry Trade Risk Premia", American Economic Review
109(12), 4142-4177. doi:10.1257/aer.20180098

Rules (meta.json "rules"):
1. Universe: the nine pairs EUR_USD, GBP_USD, AUD_USD, NZD_USD, USD_JPY,
   USD_CHF, USD_CAD, USD_NOK, USD_SEK. This gives nine non-USD currencies.
2. At the last session of each month, read each pair's annual interest-rate
   difference (base rate minus quote rate).
3. Express each non-USD currency's rate relative to USD: for BASE_USD pairs it
   is the pair's difference; for USD_QUOTE pairs it is minus the pair's
   difference.
4. Rank the nine currencies by this rate differential. Go long the top 3 and
   short the bottom 3 against USD.
5. Weights: each of the 6 currency positions has absolute weight 1/3, so gross
   exposure is 2 and the portfolio is dollar-neutral.
6. To be long a currency, hold +1/3 in BASE_USD pairs (EUR, GBP, AUD, NZD) or
   -1/3 in USD_QUOTE pairs (JPY, CHF, CAD, NOK, SEK). To be short, reverse the
   sign.
7. The three middle currencies have weight 0. Rebalance monthly; positions earn
   rollover through the engine.

Implementation notes
* The rate differentials are ``ctx.carry[pair]`` on the decision date; prices
  are not used for the signal.
* Ties are broken by pair order: the nine currencies are ranked by rate
  (descending) with a stable sort over the universe order, so with equal rates
  the earlier pair ranks higher. The top 3 of that single ranking are long,
  the last 3 are short.
* If any pair's carry is missing or not finite, the strategy holds nothing
  (all weights 0) rather than ranking an incomplete set.
* The engine's forced first decision is not a month-end; the same rule is
  applied there with that day's carry.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

N_LONG = 3
N_SHORT = 3
LEG_WEIGHT = 1.0 / 3.0

PAIRS = [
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


def _rank_key(item: tuple[int, str, float]) -> tuple[float, int]:
    # Descending by rate, ties broken by universe order.
    return (-item[2], item[0])


class Strategy(BaseStrategy):
    universe = list(PAIRS)
    rebalance = "M"
    lookback = 21

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {pair: 0.0 for pair in PAIRS}
        carry = ctx.carry

        rates: list[tuple[int, str, float]] = []
        for i, pair in enumerate(PAIRS):
            if pair not in carry:
                return flat
            diff = float(carry[pair])
            if not math.isfinite(diff):
                return flat
            base_usd = pair.endswith("_USD")
            rates.append((i, pair, diff if base_usd else -diff))

        ranked = sorted(rates, key=_rank_key)
        out = dict(flat)
        for _, pair, _ in ranked[:N_LONG]:
            out[pair] = LEG_WEIGHT if pair.endswith("_USD") else -LEG_WEIGHT
        for _, pair, _ in ranked[len(ranked) - N_SHORT:]:
            out[pair] = -LEG_WEIGHT if pair.endswith("_USD") else LEG_WEIGHT
        return out
