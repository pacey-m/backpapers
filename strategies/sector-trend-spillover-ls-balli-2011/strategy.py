"""Sector trend long-short rotation (spillover proxy).

Paper: Balli, H. O., Balli, F. and Louis, R. J. (2011), "Time-Varying Spillover
Effects on Sectoral Equity Returns", International Review of Finance.
doi:10.1111/j.1468-2443.2011.01143.x

Rules (meta.json "rules"):
1. Universe: XLB, XLE, XLF, XLI, XLK, XLP, XLU, XLV, XLY.
2. At each month-end, compute each ETF's total return over the previous 6
   months, using the close 6 months earlier (about 126 sessions) against the
   latest close.
3. Rank the 9 ETFs by that return.
4. Go long the top 3 ETFs at weight +0.25 each. Go short the bottom 3 at weight
   -0.25 each. The other 3 get weight 0. Gross exposure is 1.5 and net
   exposure is 0.
5. Rebalance monthly; trades execute at the next session's close.

Implementation notes
* The 6-month return is prices[-1] / prices[-127] - 1 on adjusted closes
  (126 sessions back, the "about 126 sessions" reading of rule 2). On a
  month-end decision the latest close is the month-end close. The engine's one
  forced first decision is not a month-end; the latest close stands in there.
* Fewer than 127 sessions of history, or any non-finite return: hold cash.
* Ties are broken by ticker order (alphabetical within equal returns): the
  ranking sorts by (-return, ticker), the first three are long and the last
  three are short.
* lookback = 150 sessions, comfortably more than the 127 rows needed.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

LOOKBACK_SESSIONS = 126
N_SIDE = 3
WEIGHT = 0.25


class Strategy(BaseStrategy):
    universe = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]
    rebalance = "M"
    lookback = 150

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < LOOKBACK_SESSIONS + 1:
            return {t: 0.0 for t in self.universe}
        latest = prices.iloc[-1]
        past = prices.iloc[-(LOOKBACK_SESSIONS + 1)]
        rets: dict[str, float] = {}
        for t in self.universe:
            p0 = float(past[t])
            p1 = float(latest[t])
            if not (math.isfinite(p0) and math.isfinite(p1)) or p0 <= 0.0:
                return {t2: 0.0 for t2 in self.universe}
            rets[t] = p1 / p0 - 1.0

        ranked = sorted(self.universe, key=lambda t: (-rets[t], t))
        out = {t: 0.0 for t in self.universe}
        for t in ranked[:N_SIDE]:
            out[t] = WEIGHT
        for t in ranked[-N_SIDE:]:
            out[t] = -WEIGHT
        return out
