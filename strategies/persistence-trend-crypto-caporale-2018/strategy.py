"""Trend following on persistent cryptocurrencies (BTC, LTC, XRP, DASH).

Paper: Caporale, G. M., Gil-Alana, L. A. and Plastun, A. (2018), "Persistence
in the cryptocurrency market", Research in International Business and Finance.
doi:10.1016/j.ribaf.2018.01.002

Rules (meta.json "rules"):
1. Universe: BTC-USD, LTC-USD, XRP-USD, DASH-USD; each has an equal risk slice
   of 25% of NAV.
2. Decide every day (UTC close). For each coin compute the return over the last
   30 days: close[t]/close[t-30]-1.
3. If the 30-day return is positive, the coin's target weight is +0.25. If
   negative, it is -0.25. If exactly zero or history is insufficient, the
   weight is 0.
4. Gross exposure is therefore at most 1.0. No leverage beyond that.
5. Positions are held until the sign changes; trades execute at the next
   session close.

Implementation notes
* Crypto runs on the 24/7 calendar, so "30 days" is 30 rows of ``prices``;
  close[t-30] is ``prices.iloc[-31]``, which needs lookback = 31.
* Rule 5 ("held until the sign changes") is read as: if a coin is already held
  with the same sign as its target, its position is kept untouched (``None``),
  so it drifts with its price and is not rebalanced back to 25% every day. A
  coin is traded only when its target sign differs from its current position
  (entry, exit to zero, or flip), and then it is set to exactly +/-0.25.
  Because kept positions drift, gross exposure can move slightly away from 1.0
  between trades.
* A missing or NaN close (or too few rows) gives target weight 0.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 30
SLICE = 0.25


class Strategy(BaseStrategy):
    universe = ["BTC-USD", "LTC-USD", "XRP-USD", "DASH-USD"]
    rebalance = "D"
    lookback = WINDOW + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None]:
        out: dict[str, float | None] = {}
        for t in self.universe:
            target = 0.0
            if t in prices.columns and len(prices) >= WINDOW + 1:
                now = float(prices[t].iloc[-1])
                then = float(prices[t].iloc[-(WINDOW + 1)])
                if math.isfinite(now) and math.isfinite(then) and then > 0.0:
                    ret = now / then - 1.0
                    if ret > 0.0:
                        target = SLICE
                    elif ret < 0.0:
                        target = -SLICE
            held = float(ctx.holdings.get(t, 0.0))
            held_sign = (held > 0.0) - (held < 0.0)
            target_sign = (target > 0.0) - (target < 0.0)
            if held_sign == target_sign and held_sign != 0:
                out[t] = None
            else:
                out[t] = target
        return out
