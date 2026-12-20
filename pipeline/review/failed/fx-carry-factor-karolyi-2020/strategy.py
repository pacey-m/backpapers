"""G10 currency carry-trade factor (high-minus-low interest rate).

Paper: Karolyi, G. A. and Wu, Y. (2020), "Is Currency Risk Priced in Global
Equity Markets?", Review of Finance. doi:10.1093/rof/rfaa026

Rules (meta.json "rules"):
1. Universe: the nine G10 currencies EUR, GBP, AUD, NZD, JPY, CHF, CAD, NOK,
   SEK, each quoted against USD through the listed pairs.
2. At each month-end session, read each pair's annual interest-rate difference
   and convert it to the foreign currency's rate minus the USD rate. For
   EUR_USD, GBP_USD, AUD_USD and NZD_USD this is the pair's difference. For
   USD_JPY, USD_CHF, USD_CAD, USD_NOK and USD_SEK it is the negative of the
   pair's difference.
3. Rank the nine currencies by this differential. Go long the top three
   (highest rates) and short the bottom three (lowest rates) against USD. Hold
   nothing in the middle three.
4. Express each position through the listed pair. A long currency means a long
   weight on EUR_USD, GBP_USD, AUD_USD or NZD_USD, or a short weight on
   USD_JPY, USD_CHF, USD_CAD, USD_NOK or USD_SEK. A short currency is the
   reverse.
5. Each of the six positions has absolute weight 1/6, so gross exposure is 1
   and net exposure to USD is about zero. Rebalance monthly and hold until the
   next month-end.

Implementation notes
* The differential comes from ctx.carry[pair] = r(base) - r(quote), known on
  the decision date; prices are not used for the signal.
* Ties are broken by alphabetical currency code: currencies are sorted by
  (-differential, code); the first three are long, the last three short.
* The engine's forced first decision is not a month-end, so it returns no
  positions (weights are zero before the first month-end session).
* If ctx.carry lacks a pair (or its value is not finite), hold nothing.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

# (currency code, pair, sign converting the pair's carry to r(ccy) - r(USD))
PAIRS = [
    ("AUD", "AUD_USD", 1.0),
    ("CAD", "USD_CAD", -1.0),
    ("CHF", "USD_CHF", -1.0),
    ("EUR", "EUR_USD", 1.0),
    ("GBP", "GBP_USD", 1.0),
    ("JPY", "USD_JPY", -1.0),
    ("NOK", "USD_NOK", -1.0),
    ("NZD", "NZD_USD", 1.0),
    ("SEK", "USD_SEK", -1.0),
]
N_SIDE = 3
WEIGHT = 1.0 / 6.0


class Strategy(BaseStrategy):
    universe = [
        "EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD",
        "USD_JPY", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK",
    ]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out = {pair: 0.0 for _, pair, _ in PAIRS}
        if not ctx.is_month_end:
            return out

        carry = dict(ctx.carry)
        ranked: list[tuple[float, str, str, float]] = []
        for ccy, pair, sign in PAIRS:
            if pair not in carry:
                return out
            value = float(carry[pair])
            if not math.isfinite(value):
                return out
            ranked.append((-sign * value, ccy, pair, sign))
        ranked.sort()

        for _, _, pair, sign in ranked[:N_SIDE]:
            out[pair] = sign * WEIGHT
        for _, _, pair, sign in ranked[-N_SIDE:]:
            out[pair] = -sign * WEIGHT
        return out
