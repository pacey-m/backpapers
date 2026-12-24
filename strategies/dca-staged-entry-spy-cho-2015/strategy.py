"""Dollar-cost averaging staged entry into SPY.

Paper: Cho, D. D. and Kuvvet, E. (2015), "Dollar-Cost Averaging: The Trade-Off
Between Risk and Return", Journal of Financial Planning.
https://nsuworks.nova.edu/hcbe_facarticles/769

Rules (meta.json "rules"):
1. Decide at each month-end session; trades fill at the next session's close.
2. Let k be the calendar month number of the decision date (January = 1, ...,
   December = 12).
3. Target weight in SPY = k/12 of NAV, so the position is 1/12 at the January
   month-end and 12/12 at the December month-end. The rest of NAV stays in
   cash with no interest.
4. At the January month-end the target drops back to 1/12, so the previous
   year's position is mostly sold and the new DCA cycle starts.
5. No shorting and no leverage.

Implementation notes
* k is the month of ctx.date. The engine's one forced initial decision, two
  sessions before OOS_START, is not a month-end; the simplest reading is to
  apply the same k/12 rule with that date's month (December, so 12/12).
* The signal needs no price history; lookback is kept small.
* Holdings drift between month-ends; the engine re-targets k/12 at each one.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

MONTHS_IN_CYCLE = 12


class Strategy(BaseStrategy):
    universe = ["SPY"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        k = int(ctx.date.month)
        return {"SPY": float(k) / MONTHS_IN_CYCLE}
