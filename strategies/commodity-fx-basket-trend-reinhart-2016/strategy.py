"""Commodity currency basket trend vs USD (10-month SMA).

Paper: Reinhart, C., Reinhart, V. R. and Trebesch, C. (2016), "Global Cycles:
Capital Flows, Commodities, and Sovereign Defaults, 1815-2015", American
Economic Review. doi:10.2139/ssrn.2744551 (our own trading adaptation of the
paper's commodity-cycle idea; the paper proposes no trading rule).

Rules (meta.json "rules"):
1. Universe: AUD_USD, NZD_USD, USD_NOK, USD_CAD. Decide on the last session of
   each month.
2. Build a synthetic commodity-currency index in logs each day:
   L = mean of [log(AUD_USD), log(NZD_USD), -log(USD_NOK), -log(USD_CAD)].
   A rising L means commodity currencies are strengthening against USD.
3. Take L at each of the last 10 month-ends, including the current one, and
   compute their simple average (the 10-month SMA).
4. If the current month-end L is above its 10-month SMA, the signal is +1
   (commodity currencies up trend). Otherwise the signal is -1.
5. Target weights with signal s: AUD_USD = +0.25*s, NZD_USD = +0.25*s,
   USD_NOK = -0.25*s, USD_CAD = -0.25*s. Gross exposure is always 1.0.
6. Always invested, long or short. Hold the weights until the next month-end.
   If fewer than 10 month-ends of history exist, hold no position.

Implementation notes
* Month-end values of L are the last daily L of each calendar month in the
  window; the decision date's L is the last row and stands in for the current
  month-end (also at the engine's forced first decision, which is not a
  month-end).
* Forex runs on the 24/5 calendar: lookback = 260 weekdays (about 12 months)
  always holds at least 10 month-ends.
* If any price needed for L is missing or non-positive on a used day, that day's
  L is NaN; NaN month-end values count as missing history, and with fewer than
  10 valid month-ends no position is held.
* Carry (rollover) is earned or paid by the engine; the signal uses spot only.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SMA_MONTHS = 10
LEG = 0.25
# +1: long the pair is long the commodity currency; -1: USD is the base.
ORIENTATION = {"AUD_USD": 1.0, "NZD_USD": 1.0, "USD_NOK": -1.0, "USD_CAD": -1.0}


class Strategy(BaseStrategy):
    universe = ["AUD_USD", "NZD_USD", "USD_NOK", "USD_CAD"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        px = prices[self.universe].where(prices[self.universe] > 0.0)
        signs = pd.Series(ORIENTATION)[self.universe]
        logs = np.log(px) * signs
        index_l = logs.mean(axis=1, skipna=False)

        month_end = index_l.groupby(index_l.index.to_period("M")).last()
        last_ten = month_end.iloc[-SMA_MONTHS:]
        if len(last_ten) < SMA_MONTHS or last_ten.isna().any():
            return {}

        sma = float(last_ten.mean())
        current = float(last_ten.iloc[-1])
        s = 1.0 if current > sma else -1.0
        return {t: float(LEG * s * ORIENTATION[t]) for t in self.universe}
