"""Price-contingent sector tilt (uninformed investor proxy).

Paper: Biais, B., Bossaerts, P. L. and Spatt, C. S. (2010), "Equilibrium Asset
Pricing and Portfolio Choice Under Asymmetric Information", Review of Financial
Studies 23(4), 1503-1543. doi:10.1093/rfs/hhp113

Rules (meta.json "rules"):
1. At each month-end, compute each sector ETF's return over the last 12 months
   excluding the most recent month (close at t-1 month divided by close at
   t-12 months, minus 1).
2. Cross-sectionally demean the nine returns and divide by the sum of absolute
   demeaned values, so the tilt vector has gross exposure 1 and sums to zero.
3. Target weight of each ETF = tilt value (long above-average sectors, short
   below-average sectors). Gross exposure is 1 and net exposure is 0.
4. Hold until the next month-end rebalance. No cash earns interest.

Implementation notes
* Month-end closes are the last close of each calendar month in the window. The
  decision date's close is the latest row, the "current month-end" (t). The
  close at t-1 month is the previous month-end row and the close at t-12 months
  is the month-end twelve rows back. (The engine's forced first decision, two
  sessions before OOS_START, is not a month-end; its latest close stands in for t.)
* If fewer than 13 month-end observations exist, the month is skipped (return
  None, no trade). With lookback = 300 sessions this does not happen in practice.
* If every demeaned return is zero (sum of absolute values is 0), or a signal
  is not finite, the portfolio is flat (all weights 0).
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SKIP_MONTHS = 1
FORMATION_MONTHS = 12
MIN_MONTH_ENDS = FORMATION_MONTHS + 1


class Strategy(BaseStrategy):
    universe = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        if len(month_end) < MIN_MONTH_ENDS:
            return None
        past = month_end.iloc[-1 - SKIP_MONTHS]
        start = month_end.iloc[-1 - FORMATION_MONTHS]
        ret = past[self.universe] / start[self.universe] - 1.0
        if not all(math.isfinite(float(v)) for v in ret):
            return {t: 0.0 for t in self.universe}
        demeaned = ret - ret.mean()
        gross = float(demeaned.abs().sum())
        if gross <= 0.0 or not math.isfinite(gross):
            return {t: 0.0 for t in self.universe}
        tilt = demeaned / gross
        return {t: float(tilt[t]) for t in self.universe}
