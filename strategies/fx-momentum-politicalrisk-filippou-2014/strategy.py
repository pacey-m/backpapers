"""G10 currency momentum (winners minus losers).

Paper: Filippou, I., Gozluklu, A. E. and Taylor, M. (2018), "Global Political
Risk and Currency Momentum", Journal of Financial and Quantitative Analysis.
doi:10.1017/s0022109018000686

Rules (meta.json "rules"):
1. Universe: 9 USD-based pairs (EUR_USD, GBP_USD, AUD_USD, NZD_USD, USD_JPY,
   USD_CHF, USD_CAD, USD_NOK, USD_SEK).
2. On the last session of each month, compute each currency's return against
   the USD over the past 63 weekdays (about 3 months). For pairs quoted
   USD_XXX, the foreign currency return is the negative of the pair's log
   return; for XXX_USD pairs it is the pair's log return.
3. Rank the 9 currencies by this foreign-currency return. Go long the top 3
   and short the bottom 3, each at weight 1/3 of the leg, so each leg has gross
   exposure 0.5 and total gross exposure is 1.0.
4. Long a foreign currency means a long position in an XXX_USD pair or a short
   position in a USD_XXX pair; short means the opposite. The middle 3
   currencies get weight 0.
5. Hold until the next month-end rebalance.

Implementation notes
* The 63-weekday log return is ln(P_t / P_{t-63}) using the decision date's
  close and the close 63 rows earlier (64 rows needed; lookback = 70).
* Each selected currency gets |weight| = 0.5 / 3 = 1/6 of NAV. A long foreign
  currency is +1/6 on XXX_USD or -1/6 on USD_XXX; a short is the opposite.
* Ties in the ranking are broken deterministically by ticker name.
* Momentum is measured on spot prices only (carry is not added to the signal);
  the engine credits/debits carry on the positions held.
* Per the extraction notes, if any pair lacks a valid price at either end of
  the 63-weekday window, the rebalance is skipped (return None, keep
  positions). The engine guarantees complete prices, so this is defensive only.
* The engine's forced first decision is not a month-end; the same rule is
  applied there with the latest close.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

LOOKBACK_DAYS = 63
N_LEG = 3
LEG_GROSS = 0.5
USD_BASE = {"USD_JPY", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK"}


class Strategy(BaseStrategy):
    universe = [
        "EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD",
        "USD_JPY", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK",
    ]
    rebalance = "M"
    lookback = 70

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if len(prices) < LOOKBACK_DAYS + 1:
            return None
        end = prices[self.universe].iloc[-1]
        start = prices[self.universe].iloc[-(LOOKBACK_DAYS + 1)]
        if end.isna().any() or start.isna().any() or (end <= 0).any() or (start <= 0).any():
            return None

        fx_ret: dict[str, float] = {}
        for t in self.universe:
            r = float(np.log(end[t] / start[t]))
            fx_ret[t] = -r if t in USD_BASE else r

        ranked = sorted(self.universe, key=lambda t: (-fx_ret[t], t))
        w = LEG_GROSS / N_LEG
        out = {t: 0.0 for t in self.universe}
        for t in ranked[:N_LEG]:
            out[t] = -w if t in USD_BASE else w
        for t in ranked[-N_LEG:]:
            out[t] = w if t in USD_BASE else -w
        return out
