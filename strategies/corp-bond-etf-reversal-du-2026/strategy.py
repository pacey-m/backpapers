"""Corporate bond ETF one-month reversal (shared-price-free).

Paper: Du, X. (2026), "Shared Prices and Bond Reversal: Observation Time in
Corporate Bond Predictability", SSRN working paper. doi:10.2139/ssrn.7813979

Rules (meta.json "rules"):
1. Universe: LQD, HYG, JNK, VCSH, VCIT, VCLT, IGSB, IGIB, EMB, BKLN.
2. At each month-end, compute each ETF's return over the last month: the close
   on the current month-end divided by the close on the previous month-end,
   minus 1.
3. Rank the ETFs by this return. Go long the 3 lowest (past losers) with weight
   +1/6 each. Go short the 3 highest (past winners) with weight -1/6 each.
   Gross exposure is 1 and net exposure is 0.
4. All other ETFs get weight 0.
5. Hold until the next month-end, then recompute. The engine executes each
   rebalance at the next session's close.
6. If fewer than 6 ETFs have valid prices, hold no position.

Implementation notes
* Month-end closes are the last close of each calendar month in the window.
  The decision date's close (the last row) is the "current month-end close";
  the previous month-end close is the last close of the preceding calendar
  month in the window. On the engine's one forced initial decision (not a
  month-end) the latest close stands in for the current month-end.
* An ETF is "valid" if both closes are finite and the previous close is
  positive. Ties in the ranking are broken by the ticker's order in
  ``universe`` (earlier ticker ranks lower).
* lookback = 60 sessions always contains the previous month-end.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

N_SIDE = 3
WEIGHT = 1.0 / 6.0
MIN_VALID = 6


class Strategy(BaseStrategy):
    universe = ["LQD", "HYG", "JNK", "VCSH", "VCIT", "VCLT", "IGSB", "IGIB", "EMB", "BKLN"]
    rebalance = "M"
    lookback = 60

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        if len(month_end) < 2:
            return {}
        current = prices.iloc[-1]
        previous = month_end.iloc[-2]

        ranked = []
        for i, t in enumerate(self.universe):
            if t not in prices.columns:
                continue
            c, p = float(current[t]), float(previous[t])
            if not (math.isfinite(c) and math.isfinite(p)) or p <= 0.0:
                continue
            ranked.append((c / p - 1.0, i, t))

        if len(ranked) < MIN_VALID:
            return {}

        ranked.sort()
        out = {t: 0.0 for t in self.universe}
        for _, _, t in ranked[:N_SIDE]:
            out[t] = WEIGHT
        for _, _, t in ranked[-N_SIDE:]:
            out[t] = -WEIGHT
        return out
