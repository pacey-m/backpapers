"""G10 currency carry and momentum combined slope portfolio.

Paper: Nucera, F., Sarno, L. and Zinna, G. (2021), "Currency Risk Premia
Redux", Review of Financial Studies. doi:10.1093/rfs/hhad049

Rules (meta.json "rules"):
1. Universe: nine currencies against USD: EUR, GBP, AUD, NZD, JPY, CHF, CAD,
   NOK, SEK, traded through the nine listed pairs.
2. At each month-end decision date, compute for every currency c its
   'currency return vs USD' over the last 63 weekdays. For pairs quoted as
   c_USD this is the pair return; for pairs quoted as USD_c it is the negative
   of the pair return, that is (P_t-63/P_t)-1.
3. Compute each currency's carry as its interest rate minus the USD rate. Take
   it from the engine's pair rate difference (base minus quote): for c_USD use
   the difference as given; for USD_c use its negative.
4. Rank the nine currencies by carry (highest = 9) and by the 63-day return
   (highest = 9). The combined score is the sum of the two ranks, with ties
   broken by carry.
5. Go long the 3 currencies with the highest combined score and short the 3
   with the lowest. Each leg gets weight 0.25, so gross exposure is 1.5 and
   the 3 middle currencies get 0.
6. Implement a long position in currency c as a long c_USD pair or a short
   USD_c pair, and a short position in c as the opposite. Each currency maps
   to exactly one pair, so the pair weight is the signed currency weight.
7. Hold until the next month-end, then recompute and rebalance. The strategy
   is always invested, long-short, and is not tied to equity markets.

Implementation notes
* "Each leg gets weight 0.25" is read as 0.25 per currency (3 long x 0.25 +
  3 short x 0.25 = 1.5 gross), matching the stated gross exposure.
* Ties within the carry or momentum ranking get the average rank (pandas
  method="average"). Ties in the combined score are broken by the higher
  carry; any remaining tie by pair name, so the result is deterministic.
* If fewer than 64 weekdays of prices are available, or a price is missing or
  non-positive, the rebalance is skipped (None: keep current positions), as
  the extraction notes say. If ctx.carry lacks any pair, the strategy holds
  nothing (the carry signal cannot be computed).
* The engine's forced first decision is not a month-end; the same rule is
  applied on that date.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

MOM_WINDOW = 63
N_LEG = 3
LEG_WEIGHT = 0.25

# +1: pair is c_USD (long pair = long currency); -1: pair is USD_c.
PAIR_SIGN = {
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
    universe = list(PAIR_SIGN)
    rebalance = "M"
    lookback = 80

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if len(prices) < MOM_WINDOW + 1:
            return None

        now = prices.iloc[-1]
        then = prices.iloc[-1 - MOM_WINDOW]
        mom: dict[str, float] = {}
        carry: dict[str, float] = {}
        for pair, sign in PAIR_SIGN.items():
            p1, p0 = float(now[pair]), float(then[pair])
            if not (math.isfinite(p1) and math.isfinite(p0)) or p1 <= 0.0 or p0 <= 0.0:
                return None
            mom[pair] = p1 / p0 - 1.0 if sign > 0 else p0 / p1 - 1.0
            if pair not in ctx.carry:
                return {}
            c = float(ctx.carry[pair])
            if not math.isfinite(c):
                return {}
            carry[pair] = sign * c

        carry_s = pd.Series(carry)
        mom_s = pd.Series(mom)
        score = carry_s.rank(method="average") + mom_s.rank(method="average")

        order = sorted(
            self.universe,
            key=lambda p: (-float(score[p]), -carry[p], p),
        )
        longs = order[:N_LEG]
        shorts = order[-N_LEG:]

        out: dict[str, float] = {p: 0.0 for p in self.universe}
        for p in longs:
            out[p] = float(PAIR_SIGN[p] * LEG_WEIGHT)
        for p in shorts:
            out[p] = float(-PAIR_SIGN[p] * LEG_WEIGHT)
        return out
