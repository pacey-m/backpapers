"""G10 FX 12-month momentum, long top 3 / short bottom 3.

Paper: Melvin, M. T. and Shand, D. D. (2011), "Active Currency Investing and
Performance Benchmarks", The Journal of Portfolio Management 37(2), 46-59.
doi:10.3905/jpm.2011.37.2.046

Rules (meta.json "rules"):
1. At each month-end decision date, compute for each of the ten G10 currencies
   (USD, EUR, JPY, GBP, CHF, CAD, AUD, NZD, NOK, SEK) its 12-month return
   against USD. Use the spot price change over the last 252 weekdays, which is
   about 12 months. For USD_xxx pairs the currency return is the inverse of the
   pair's return; USD itself has a return of 0.
2. Rank the ten currencies by this return. Long the 3 highest-ranked and short
   the 3 lowest-ranked.
3. Implement each non-USD leg through its USD pair. Going long currency c uses
   weight +0.25 in a pair quoted CCY_USD (EUR_USD, GBP_USD, AUD_USD, NZD_USD)
   and weight -0.25 in a pair quoted USD_CCY (USD_JPY, USD_CHF, USD_CAD,
   USD_NOK, USD_SEK). Going short currency c uses the opposite sign.
4. If USD is among the top 3 or bottom 3, it has no pair of its own. Its
   exposure is implied by the other legs, so skip it and hold only the non-USD
   legs of the selection.
5. Pairs not selected get weight 0. Gross exposure is at most 1.5. Hold the
   weights until the next month-end.

Implementation notes
* Currency return vs USD is the log return ln(P_t / P_{t-252}) for CCY_USD
  pairs and its negative for USD_CCY pairs (the inverse pair's return). Log and
  simple returns give the same ranking, since every return is against USD.
* 252 weekdays of change need 253 rows; lookback = 300.
* Ties are broken deterministically by currency code (alphabetical).
* If any currency's return cannot be computed (missing price), hold nothing.
* The forced first decision is not a month-end; the latest close is used there.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

LOOKBACK_DAYS = 252
N_SELECT = 3
LEG = 0.25

# currency -> (pair, sign of the pair weight for a long position in the currency)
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


class Strategy(BaseStrategy):
    universe = [
        "EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD",
        "USD_JPY", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK",
    ]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}
        if len(prices) < LOOKBACK_DAYS + 1:
            return flat

        returns: dict[str, float] = {"USD": 0.0}
        for ccy, (pair, sign) in PAIRS.items():
            p_now = float(prices[pair].iloc[-1])
            p_then = float(prices[pair].iloc[-1 - LOOKBACK_DAYS])
            if not (math.isfinite(p_now) and math.isfinite(p_then)) or p_now <= 0 or p_then <= 0:
                return flat
            returns[ccy] = sign * math.log(p_now / p_then)

        ranked = sorted(returns, key=lambda c: (-returns[c], c))
        top = ranked[:N_SELECT]
        bottom = ranked[-N_SELECT:]

        out = dict(flat)
        for ccy in top:
            if ccy in PAIRS:
                pair, sign = PAIRS[ccy]
                out[pair] = sign * LEG
        for ccy in bottom:
            if ccy in PAIRS:
                pair, sign = PAIRS[ccy]
                out[pair] = -sign * LEG
        return out
