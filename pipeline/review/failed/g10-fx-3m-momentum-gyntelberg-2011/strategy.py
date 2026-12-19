"""G10 FX 3-month cross-sectional momentum against the US dollar.

Paper: Gyntelberg, J. and Schrimpf, A. (2011), "FX strategies in periods of
distress", BIS Quarterly Review.
https://econpapers.repec.org/article/bisbisqtr/1112e.htm

Rules (meta.json "rules"):
1. Universe: EUR_USD, GBP_USD, AUD_USD, NZD_USD, USD_JPY, USD_CHF, USD_CAD,
   USD_NOK, USD_SEK, which are the nine G10 currencies against USD.
2. On the last weekday session of each month, compute each currency's trailing
   3-month return against USD over 63 weekday sessions:
   close(t)/close(t-63)-1 for the pair.
3. For pairs quoted as EUR_USD, GBP_USD, AUD_USD and NZD_USD, the currency's
   return equals the pair return. For pairs quoted as USD_xxx (JPY, CHF, CAD,
   NOK, SEK), the currency's return is the negative of the pair return,
   i.e. -(close(t)/close(t-63)-1).
4. Rank the nine currencies by this return. Go long the top 3 currencies and
   short the bottom 3. The middle 3 get weight 0.
5. Long a currency means a positive weight on EUR_USD, GBP_USD, AUD_USD or
   NZD_USD, or a negative weight on USD_JPY, USD_CHF, USD_CAD, USD_NOK or
   USD_SEK. Short a currency is the opposite.
6. Each of the 6 positions has an absolute weight of 0.30, so gross exposure is
   1.8 and the book is roughly USD-neutral. Hold until the next month-end
   rebalance.

Implementation notes
* close(t-63) is the row 63 sessions before the decision date, so 64 rows are
  needed; lookback = 70 leaves a small margin. With fewer than 64 rows, or any
  missing or non-positive price in the two rows used, the rebalance is skipped
  (return None), as the extraction notes ask.
* The signal uses spot prices only; the engine's rollover (carry) affects P&L
  but not the ranking.
* Ties in the ranking are broken by ticker name (alphabetical) for determinism.
* The engine's one forced initial decision (not a month-end) applies the same
  rule with the latest close.
* The computation reads only the two rows it needs as numpy arrays, so each
  call is constant-time.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

LOOKBACK_SESSIONS = 63
N_SIDE = 3
POSITION_WEIGHT = 0.30
UNIVERSE = [
    "EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD",
    "USD_JPY", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK",
]
USD_BASE = frozenset({"USD_JPY", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK"})


class Strategy(BaseStrategy):
    universe = list(UNIVERSE)
    rebalance = "M"
    lookback = 70

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if len(prices) < LOOKBACK_SESSIONS + 1:
            return None
        cols = [t for t in UNIVERSE if t in prices.columns]
        if len(cols) != len(UNIVERSE):
            return None
        arr = prices[UNIVERSE].to_numpy(dtype=float, copy=True)
        now = arr[-1]
        past = arr[-1 - LOOKBACK_SESSIONS]
        if not (np.all(np.isfinite(now)) and np.all(np.isfinite(past)) and np.all(past > 0.0)):
            return None

        pair_ret = now / past - 1.0
        sign = np.array([-1.0 if t in USD_BASE else 1.0 for t in UNIVERSE])
        ccy_ret = pair_ret * sign

        order = sorted(range(len(UNIVERSE)), key=lambda i: (-float(ccy_ret[i]), UNIVERSE[i]))
        longs = order[:N_SIDE]
        shorts = order[-N_SIDE:]

        out: dict[str, float] = {t: 0.0 for t in UNIVERSE}
        for i in longs:
            out[UNIVERSE[i]] = float(POSITION_WEIGHT * sign[i])
        for i in shorts:
            out[UNIVERSE[i]] = float(-POSITION_WEIGHT * sign[i])
        return out
