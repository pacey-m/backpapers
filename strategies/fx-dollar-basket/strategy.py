"""Foreign currencies against the US dollar, equal weight (forex benchmark).

Not from a paper: the benchmark every forex strategy is compared against. It is
the "dollar factor" of the currency literature: the average return of the other
nine G10 currencies against the dollar, including their interest rates (carry).

Rules (meta.json "rules"):
1. Each month, put 1/9 of NAV long each of the euro, pound, Australian dollar,
   New Zealand dollar, Canadian dollar, Swiss franc, Norwegian krone, Swedish
   krona and yen against the US dollar: +1/9 on EUR_USD, GBP_USD, AUD_USD and
   NZD_USD (the dollar is the quote), -1/9 on USD_CAD, USD_CHF, USD_NOK, USD_SEK
   and USD_JPY (the dollar is the base, so being long the other currency is short
   the pair).
2. Rebalance back to these weights on the last weekday of each month.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

QUOTED_IN_USD = ("EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD")
USD_BASE = ("USD_CAD", "USD_CHF", "USD_NOK", "USD_SEK", "USD_JPY")


class Strategy(BaseStrategy):
    universe = list(QUOTED_IN_USD + USD_BASE)
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        w = 1.0 / 9.0
        out = {p: w for p in QUOTED_IN_USD}
        out.update({p: -w for p in USD_BASE})
        return out
