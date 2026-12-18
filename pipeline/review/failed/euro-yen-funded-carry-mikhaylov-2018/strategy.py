"""Carry trade funded in EUR and JPY.

Paper: Mikhaylov, A. Y., Sokolinskaya, N. E. and Nyangarika, A. M. (2018),
"Optimal Carry Trade Strategy Based on Currencies of Energy and Developed
Economies", Journal of Reviews on Global Economics 7.
doi:10.6000/1929-7092.2018.07.54

Rules (meta.json "rules"):
1. Funding currencies are EUR and JPY. Target currencies are AUD, NZD, GBP,
   CAD and NOK.
2. At each month-end, read the annual interest-rate difference of each pair of
   the form TARGET versus funding (using the available quoting convention: for
   example EUR_AUD short, AUD_JPY long).
3. For each target currency, pick the funding currency (EUR or JPY) with the
   lower interest rate and compute the differential, target rate minus
   funding rate.
4. Keep the 3 target currencies with the largest differentials, and only those
   whose differential is positive.
5. Go long each selected target against its funding currency with weight 0.25
   of NAV (total gross exposure at most 0.75). A short EUR_AUD position
   corresponds to long AUD against EUR. Express the long-target view with the
   pair in the instruments list, with the sign set accordingly.
6. Any slot with no positive differential stays in cash (weight 0).
7. Hold until the next month-end, then re-rank.

Implementation notes
* ctx.carry[pair] = r(base) - r(quote). For target T:
    differential vs JPY = ctx.carry["T_JPY"]   (long T_JPY: weight +0.25)
    differential vs EUR = -ctx.carry["EUR_T"]  (long T vs EUR: weight -0.25 on EUR_T)
  The funding currency with the lower rate is the one giving the larger
  differential, so the two comparisons are the same thing. On an exact tie EUR
  is used.
* A target is skipped when either of its two pairs is missing (or non-finite)
  in ctx.carry, because the lower-rate funding currency cannot then be
  determined.
* Ranking ties are broken by the fixed target order AUD, NZD, GBP, CAD, NOK.
* The USD pairs in the universe are not traded (always weight 0); they are
  listed only as helpers.
* The signal uses carry only, not prices, so lookback is minimal and prices
  are never touched. Each carry entry is read exactly once with .get. The
  engine's forced first decision is not a month-end; the same rule is applied
  there.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

# (target, EUR-funded pair, JPY-funded pair)
TARGET_PAIRS = [
    ("AUD", "EUR_AUD", "AUD_JPY"),
    ("NZD", "EUR_NZD", "NZD_JPY"),
    ("GBP", "EUR_GBP", "GBP_JPY"),
    ("CAD", "EUR_CAD", "CAD_JPY"),
    ("NOK", "EUR_NOK", "NOK_JPY"),
]
UNIVERSE = [
    "EUR_USD", "USD_JPY", "AUD_USD", "NZD_USD", "GBP_USD", "USD_CAD", "USD_NOK",
    "EUR_AUD", "EUR_NZD", "EUR_GBP", "EUR_CAD", "EUR_NOK",
    "AUD_JPY", "NZD_JPY", "GBP_JPY", "CAD_JPY", "NOK_JPY",
]
TOP_N = 3
SLOT_WEIGHT = 0.25


def _rate(carry, pair: str) -> float | None:
    value = carry.get(pair)
    if value is None:
        return None
    value = float(value)
    return value if math.isfinite(value) else None


class Strategy(BaseStrategy):
    universe = list(UNIVERSE)
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        carry = ctx.carry
        candidates = []  # (differential, order, pair, sign)
        for order, (_, eur_pair, jpy_pair) in enumerate(TARGET_PAIRS):
            c_eur = _rate(carry, eur_pair)
            c_jpy = _rate(carry, jpy_pair)
            if c_eur is None or c_jpy is None:
                continue
            diff_eur = -c_eur
            diff_jpy = c_jpy
            if diff_jpy > diff_eur:
                candidates.append((diff_jpy, order, jpy_pair, 1.0))
            else:
                candidates.append((diff_eur, order, eur_pair, -1.0))

        candidates.sort(key=lambda c: (-c[0], c[1]))
        out = {t: 0.0 for t in UNIVERSE}
        for diff, _, pair, sign in candidates[:TOP_N]:
            if diff > 0.0:
                out[pair] = sign * SLOT_WEIGHT
        return out
