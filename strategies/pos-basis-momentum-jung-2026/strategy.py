"""Long-only positive basis momentum in commodities (ETF curve proxy).

Paper: Jung, D. and Uhl, B. (2026), "The Asymmetry of Basis Momentum in
Commodity Futures", SSRN working paper. doi:10.2139/ssrn.7688304

Rules (meta.json "rules"):
1. Use three pairs, each made of a traded front ETF and a signal-only deferred
   ETF: crude oil (USO, USL), natural gas (UNG, UNL) and broad commodities
   (GSG, DBC). USL, UNL and DBC always have weight 0.
2. At each month-end, take adjusted closes on the last session of the current
   month and on the last session of the month 12 months earlier, that is 12
   month-ends back. Compute each ETF's 12-month return as
   close_now / close_12m_ago - 1.
3. Basis momentum of a pair = 12-month return of the front ETF minus 12-month
   return of the deferred ETF.
4. If a pair's basis momentum is strictly positive, give its front ETF (USO,
   UNG or GSG) a weight of 1/3 of NAV. Otherwise its weight is 0, and the
   strategy never shorts.
5. The unallocated part of the capital stays in cash, which earns nothing.
   Gross exposure is therefore 0, 1/3, 2/3 or 1.
6. Rebalance monthly to these target weights. Trades execute at the next
   session's close.

Implementation notes
* Month-end closes are the last close of each calendar month in the window;
  the decision date's close is the latest one. (The engine's forced initial
  decision is not a month-end; there the latest close stands in for it.)
* The close 12 month-ends back is the 13th-from-last month-end row. A pair
  with fewer than 13 month-end rows, or with a missing or non-positive price
  at either date, gets weight 0. Basis momentum of exactly 0 is not positive.
* lookback = 300 sessions (about 14 months) always holds 13 month-ends.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

PAIRS = [("USO", "USL"), ("UNG", "UNL"), ("GSG", "DBC")]
MONTHS_BACK = 12
SLICE = 1.0 / 3.0


def _ret(now: float, then: float) -> float:
    if not (math.isfinite(now) and math.isfinite(then)) or then <= 0.0:
        return float("nan")
    return now / then - 1.0


class Strategy(BaseStrategy):
    universe = ["USO", "USL", "UNG", "UNL", "GSG", "DBC"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out = {t: 0.0 for t in self.universe}
        month_end = prices.groupby(prices.index.to_period("M")).last()
        if len(month_end) < MONTHS_BACK + 1:
            return out
        now = month_end.iloc[-1]
        then = month_end.iloc[-(MONTHS_BACK + 1)]
        for front, deferred in PAIRS:
            r_front = _ret(float(now[front]), float(then[front]))
            r_def = _ret(float(now[deferred]), float(then[deferred]))
            if not (math.isfinite(r_front) and math.isfinite(r_def)):
                continue
            if r_front - r_def > 0.0:
                out[front] = SLICE
        return out
