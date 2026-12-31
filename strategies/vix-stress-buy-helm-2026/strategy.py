"""Buy the S&P 500 after VIX stress.

Paper: Helm, C. (2026), "How Wise Is the Crowd? Timing and Selection Skill of
Retail Social-Trading Portfolios", Figshare. doi:10.6084/m9.figshare.34781523

Rules (meta.json "rules"):
1. Decide at the last session of each week, using weekly closes: the ^VIX close
   on the last session of the current week and of each of the 12 weeks before it
   (13 weekly values).
2. A week counts as a stress week when its ^VIX weekly close is strictly above 30.
3. Each stress week opens a slice of 1/13 of NAV in SPY that is held for 13
   weeks, so the SPY weight is the number of stress weeks among the last 13
   weekly closes divided by 13, between 0 and 1 (overlapping slices are our
   choice).
4. Capital not in SPY stays in cash. There are no short positions, other filters
   or stops, and ^VIX always has weight 0. The strategy is expected to be fully
   out of the market most of the time, well over two thirds of weeks.

Implementation notes
* A week's close is the last available ^VIX close in the Monday-to-Friday week
  (bins ending Friday), so missing values within a week are skipped. The current
  week is included.
* A week with no ^VIX value at all is not a stress week. If fewer than 13 weeks
  are available, the count is still divided by 13.
* The engine's one forced initial decision may fall mid-week; the latest close
  then stands in for the current week's close.
* The target weight is returned every week, so the SPY position is reset to
  count / 13 of NAV at each weekly decision.
* lookback = 80 sessions always covers at least 13 weeks.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

WEEKS = 13
VIX_THRESHOLD = 30.0


class Strategy(BaseStrategy):
    universe = ["SPY", "^VIX"]
    rebalance = "W"
    lookback = 80

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        weekly = prices["^VIX"].resample("W-FRI").last()
        stress_weeks = int((weekly.iloc[-WEEKS:] > VIX_THRESHOLD).sum())
        return {"SPY": float(stress_weeks / WEEKS), "^VIX": 0.0}
