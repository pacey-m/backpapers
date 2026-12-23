"""G10 FX carry trade (forward bias, order-flow paper).

Paper: Breedon, F., Rime, D. and Vitale, P. (2016), "Carry Trades, Order Flow,
and the Forward Bias Puzzle", Journal of Money, Credit and Banking.
doi:10.1111/jmcb.12328

Rules (meta.json "rules"):
1. Universe: nine currencies (EUR, GBP, AUD, NZD, JPY, CHF, CAD, NOK, SEK),
   each traded through its pair against USD.
2. At each month-end, read each pair's annual interest-rate difference (base
   minus quote) on the decision date. Convert it to each currency's rate
   relative to USD: for pairs quoted XXX_USD use the difference as is; for
   pairs quoted USD_XXX use its negative.
3. Rank the nine currencies by this relative rate. Go long the top 3 and short
   the bottom 3 currencies against USD, each with weight 1/3 of NAV. Total
   gross exposure is 2.
4. Long a currency means a long weight on XXX_USD or a short weight on
   USD_XXX. Short a currency means the opposite. Hold the middle 3 currencies
   at zero weight.
5. Rebalance monthly at the last session of the month. Trades execute as the
   engine defines. Hold positions until the next rebalance.

Implementation notes
* Rates come from ctx.carry[pair] = r(base) - r(quote), known on the decision
  date. Prices are not used for the signal.
* If any pair's carry is missing or not finite, the strategy holds nothing
  (returns {}), following the engine's forex guidance ("If ctx.carry lacks a
  pair the rules need, hold nothing"), rather than keeping stale positions.
* Ties in the ranking are broken deterministically by the universe order
  (stable sort).
* The engine's forced first decision is not a month-end; the same rule is
  applied there with that day's rates.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

N_SIDE = 3
LEG_WEIGHT = 1.0 / 3.0

# pair -> +1 if the currency is the base (XXX_USD), -1 if it is the quote (USD_XXX)
PAIRS = {
    "EUR_USD": 1.0,
    "GBP_USD": 1.0,
    "AUD_USD": 1.0,
    "NZD_USD": 1.0,
    "USD_JPY": -1.0,
    "USD_CHF": -1.0,
    "USD_CAD": -1.0,
    "USD_NOK": -1.0,
    "USD_SEK": -1.0,
}


class Strategy(BaseStrategy):
    universe = list(PAIRS)
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        rel: list[tuple[str, float]] = []
        for pair, sign in PAIRS.items():
            c = ctx.carry.get(pair)
            if c is None or not math.isfinite(float(c)):
                return {}
            rel.append((pair, sign * float(c)))

        ranked = sorted(rel, key=lambda x: -x[1])  # stable: ties keep universe order
        longs = [p for p, _ in ranked[:N_SIDE]]
        shorts = [p for p, _ in ranked[-N_SIDE:]]

        out = {p: 0.0 for p in PAIRS}
        for p in longs:
            out[p] = float(PAIRS[p] * LEG_WEIGHT)
        for p in shorts:
            out[p] = float(-PAIRS[p] * LEG_WEIGHT)
        return out
