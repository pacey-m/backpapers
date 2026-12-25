"""Currency value: long-horizon spot reversal rank portfolio (G10).

Paper: Menkhoff, L., Sarno, L., Schmeling, M. and Schrimpf, A. (2016),
"Currency Value", Review of Financial Studies 30(2), 416-441.
doi:10.1093/rfs/hhw067

Rules (meta.json "rules"):
1. Universe: nine G10 currencies against USD (EUR, GBP, AUD, NZD, JPY, CHF,
   CAD, NOK, SEK), traded through the pairs EUR_USD, GBP_USD, AUD_USD,
   NZD_USD, USD_JPY, USD_CHF, USD_CAD, USD_NOK, USD_SEK.
2. At each month-end session, for each currency compute the foreign
   currency's log change in value against USD over the last 650 weekdays.
   For EUR_USD, GBP_USD, AUD_USD and NZD_USD this is ln(P_t/P_{t-650}).
   For the USD_xxx pairs it is -ln(P_t/P_{t-650}).
3. The value signal is the negative of that change, so a currency that has
   depreciated the most scores highest (cheap).
4. Rank the nine signals (1 = lowest). Raw weight = rank minus the mean rank.
   Scale all weights so the sum of absolute weights equals 1.0, giving
   roughly 0.5 long and 0.5 short in foreign currencies.
5. Convert currency weights into pair weights: the pair weight equals the
   currency weight for EUR_USD, GBP_USD, AUD_USD and NZD_USD, and equals
   minus the currency weight for USD_JPY, USD_CHF, USD_CAD, USD_NOK and
   USD_SEK.
6. Hold until the next month-end, then recompute. The strategy is always
   invested in the long and short legs; no cash timing.

Implementation notes
* lookback = 651 weekdays, so P_{t-650} is the first row of the window and
  P_t the last (the decision date's close).
* Tied signals (practically never happen) get the average of their ranks
  (pandas' default ranking), which keeps the result deterministic.
* If any pair lacks the 651 prices needed, or a price is missing or not
  positive, the rebalance is skipped and positions are kept (return None).
* If every signal is identical (all ranks equal), all weights are zero.
* The engine's one forced initial decision is not a month-end; there the
  latest close stands in for the month-end close.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

HORIZON = 650
GROSS = 1.0
USD_QUOTE = ["EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD"]
USD_BASE = ["USD_JPY", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK"]


class Strategy(BaseStrategy):
    universe = USD_QUOTE + USD_BASE
    rebalance = "M"
    lookback = HORIZON + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if len(prices) < HORIZON + 1:
            return None
        window = prices[self.universe]
        start = window.iloc[-(HORIZON + 1)]
        end = window.iloc[-1]
        if start.isna().any() or end.isna().any() or (start <= 0).any() or (end <= 0).any():
            return None

        pair_change = np.log(end / start)
        sign = pd.Series({t: (1.0 if t in USD_QUOTE else -1.0) for t in self.universe})
        currency_change = pair_change * sign
        signal = -currency_change

        ranks = signal.rank()
        raw = ranks - ranks.mean()
        total = float(raw.abs().sum())
        if total <= 0.0:
            return {t: 0.0 for t in self.universe}
        currency_weight = raw * (GROSS / total)

        pair_weight = currency_weight * sign
        return {t: float(pair_weight[t]) for t in self.universe}
