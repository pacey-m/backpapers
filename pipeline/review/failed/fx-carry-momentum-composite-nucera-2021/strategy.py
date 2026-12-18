"""G10 currency carry plus momentum composite, long-short.

Paper: Nucera, F., Sarno, L. and Zinna, G. (2021), "Currency Risk Premia Redux",
Review of Financial Studies. doi:10.1093/rfs/hhad049

Rules (meta.json "rules"):
1. Universe: 10 G10 currencies (USD, EUR, JPY, GBP, CHF, CAD, AUD, NZD, NOK,
   SEK), traded through the nine USD pairs.
2. At each month-end decision date, compute for each non-USD currency its
   interest-rate differential versus USD, using each pair's annual rate
   difference and signing it so that a positive value means the currency yields
   more than USD. USD gets 0.
3. Compute each currency's momentum as its USD-denominated spot return over the
   previous 260 weekdays (about 12 months), signing it so that a positive value
   means the currency appreciated against USD. USD gets 0.
4. Rank the 10 currencies by carry and by momentum (rank 1 = lowest) and average
   the two ranks into a composite score.
5. Go long the 3 currencies with the highest composite score and short the 3
   with the lowest, each at 1/4 of NAV (gross exposure 1.5).
6. Express each currency position through its USD pair: long currency X means
   long EUR_USD-style pairs where X is the base, or short USD_X pairs where X is
   the quote, and the reverse for a short. If USD is in a leg, it is the
   implicit residual and needs no separate trade.
7. Hold until the next month-end, then recompute. No stops. Positions need no
   cash.

Implementation notes
* Carry: ctx.carry[pair] = r(base) - r(quote); a currency's differential vs USD
  is +carry when it is the base (X_USD) and -carry when it is the quote (USD_X).
* Momentum: the pair's return over 260 weekdays is P[t] / P[t-260] - 1. When the
  currency is the quote (USD_X), its USD-denominated return is P[t-260] / P[t] - 1
  (the inverted rate), so a positive value means X appreciated against USD.
* Ties within the carry or momentum ranking use average ranks. Ties in the
  composite score when picking the 3 longs / 3 shorts are broken
  deterministically by currency code (alphabetical).
* Pair weights accumulate each currency's weight with its sign (+1 base,
  -1 quote); USD legs are skipped, so gross exposure is 1.5 or 1.25 when USD is
  selected.
* If a needed carry value or price is missing or not finite, hold nothing.
* lookback = 300 weekdays (261 rows are needed for the 260-weekday return).
* Computation uses only the two price rows needed and plain Python ranking, to
  keep each call cheap.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MOM_WINDOW = 260
N_LEG = 3
LEG_WEIGHT = 0.25

UNIVERSE = ["EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD",
            "USD_JPY", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK"]

# currency -> (pair, sign of the currency in that pair: +1 base, -1 quote)
PAIRS = {
    "EUR": ("EUR_USD", 1.0),
    "GBP": ("GBP_USD", 1.0),
    "AUD": ("AUD_USD", 1.0),
    "NZD": ("NZD_USD", 1.0),
    "JPY": ("USD_JPY", -1.0),
    "CHF": ("USD_CHF", -1.0),
    "CAD": ("USD_CAD", -1.0),
    "NOK": ("USD_NOK", -1.0),
    "SEK": ("USD_SEK", -1.0),
}


def _avg_rank(values: dict[str, float]) -> dict[str, float]:
    """Average ranks, 1 = lowest."""
    vals = list(values.values())
    out = {}
    for k, v in values.items():
        less = sum(1 for x in vals if x < v)
        equal = sum(1 for x in vals if x == v)
        out[k] = less + (equal + 1) / 2.0
    return out


class Strategy(BaseStrategy):
    universe = list(UNIVERSE)
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {p: 0.0 for p in UNIVERSE}
        if len(prices) < MOM_WINDOW + 1:
            return flat
        for p in UNIVERSE:
            if p not in prices.columns:
                return flat

        sub = prices[UNIVERSE]
        now = sub.iloc[-1].to_numpy(dtype=float)
        then = sub.iloc[-1 - MOM_WINDOW].to_numpy(dtype=float)
        col = {p: i for i, p in enumerate(UNIVERSE)}

        carry = {"USD": 0.0}
        mom = {"USD": 0.0}
        for ccy, (pair, sign) in PAIRS.items():
            c = ctx.carry.get(pair)
            if c is None:
                return flat
            c = float(c)
            p_now = float(now[col[pair]])
            p_then = float(then[col[pair]])
            if (not math.isfinite(c) or not np.isfinite(p_now) or not np.isfinite(p_then)
                    or p_now <= 0.0 or p_then <= 0.0):
                return flat
            carry[ccy] = sign * c
            ratio = p_now / p_then
            mom[ccy] = (ratio if sign > 0 else 1.0 / ratio) - 1.0

        carry_rank = _avg_rank(carry)
        mom_rank = _avg_rank(mom)
        score = {k: (carry_rank[k] + mom_rank[k]) / 2.0 for k in carry}

        names = sorted(score)  # alphabetical tie-break (sorts are stable)
        longs = sorted(names, key=lambda k: -score[k])[:N_LEG]
        shorts = sorted(names, key=lambda k: score[k])[:N_LEG]

        out = dict(flat)
        legs = [(c, LEG_WEIGHT) for c in longs] + [(c, -LEG_WEIGHT) for c in shorts]
        for ccy, w in legs:
            if ccy == "USD":
                continue
            pair, sign = PAIRS[ccy]
            out[pair] += sign * w
        return {p: float(w) for p, w in out.items()}
