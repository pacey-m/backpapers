"""Dollar carry trade: long or short all G10 currencies against the US dollar, by the average interest-rate gap.

Paper: Lustig, H., Roussanov, N. and Verdelhan, A. (2014), "Countercyclical
currency risk premia", Journal of Financial Economics 111(3), 527-553.

Rules (meta.json "rules"):
1. At each month-end, for each of the nine G10 currencies other than the dollar,
   take its short-term interest rate minus the US rate, known that day
   (ctx.carry of its pair against USD, sign turned when the dollar is the base).
2. Average the nine differences (the average forward discount).
3. If the average is positive, go long all nine currencies against the dollar;
   if negative, short all nine (that is, long the dollar). Each currency gets
   1/9 of NAV, so gross exposure is 100%.
4. Pair weights: a currency quoted against the dollar (EUR_USD, GBP_USD,
   AUD_USD, NZD_USD) gets its own weight; for a pair with the dollar as base
   (USD_JPY, USD_CHF, USD_CAD, USD_NOK, USD_SEK) the weight's sign is turned.
5. If no rates are known, hold nothing. The rollover is credited or charged
   each session; positions need no cash.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SIGN = {"EUR_USD": 1.0, "GBP_USD": 1.0, "AUD_USD": 1.0, "NZD_USD": 1.0,
        "USD_JPY": -1.0, "USD_CHF": -1.0, "USD_CAD": -1.0, "USD_NOK": -1.0, "USD_SEK": -1.0}


class Strategy(BaseStrategy):
    universe = ["EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD", "USD_JPY", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK"]
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        gaps = [SIGN[p] * ctx.carry[p] for p in self.universe if p in ctx.carry]
        if not gaps:
            return {p: 0.0 for p in self.universe}
        avg = sum(gaps) / len(gaps)
        side = 1.0 if avg > 0 else -1.0
        size = 1.0 / len(self.universe)
        return {p: side * SIGN[p] * size for p in self.universe}
