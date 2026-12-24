"""Return-chasing ETF flow momentum (sector ETF long-short).

Paper: Clifford, C. P., Fulkerson, J. A. and Jordan, B. D. (2014), "What Drives
ETF Flows?", Financial Review. doi:10.1111/fire.12049

Rules (meta.json "rules"):
1. Universe: XLB, XLE, XLF, XLI, XLK, XLP, XLU, XLV, XLY.
2. At each month-end, take the adjusted close of each ETF at the last session of
   each of the last 13 months.
3. Signal = return from the month-end 12 months ago to the month-end 1 month ago
   (the 12-1 momentum, skipping the most recent month).
4. Rank the 9 ETFs by signal. Go long the top 3 at +1/6 each and short the
   bottom 3 at -1/6 each. Gross exposure is 1 and net exposure is 0. The
   remaining 3 ETFs get weight 0.
5. Hold until the next month-end, then recompute and rebalance. The strategy is
   always invested after the first 13 months of history.

Implementation notes
* Month-end closes are the last close of each calendar month in the window. The
  decision date's close is the latest row, i.e. the current month-end (index -1);
  the month-end 1 month ago is index -2 and the one 12 months ago is index -13.
  (On the engine's forced initial decision, which is not a month-end, the latest
  close stands in for the current month-end; it is not used by the signal.)
* lookback = 300 sessions (about 14 months) always contains at least 13
  month-ends. With fewer than 13 month-ends, or a missing/invalid price, the
  strategy holds nothing (all weights 0).
* Ties in the ranking are broken by ticker order in ``universe``.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

MONTHS_NEEDED = 13
N_SIDE = 3
SIDE_WEIGHT = 1.0 / 6.0


class Strategy(BaseStrategy):
    universe = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}
        month_end = prices[self.universe].groupby(prices.index.to_period("M")).last()
        if len(month_end) < MONTHS_NEEDED:
            return flat

        start = month_end.iloc[-MONTHS_NEEDED]   # month-end 12 months ago
        end = month_end.iloc[-2]                 # month-end 1 month ago
        signal: dict[str, float] = {}
        for t in self.universe:
            p0, p1 = float(start[t]), float(end[t])
            if not (math.isfinite(p0) and math.isfinite(p1)) or p0 <= 0.0:
                return flat
            signal[t] = p1 / p0 - 1.0

        order = {t: i for i, t in enumerate(self.universe)}
        ranked = sorted(self.universe, key=lambda t: (-signal[t], order[t]))
        out = dict(flat)
        for t in ranked[:N_SIDE]:
            out[t] = SIDE_WEIGHT
        for t in ranked[-N_SIDE:]:
            out[t] = -SIDE_WEIGHT
        return out
