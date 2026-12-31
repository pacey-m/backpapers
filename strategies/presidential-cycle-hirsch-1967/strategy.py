"""Presidential Election Cycle.

Source: Yale Hirsch (1967), "Stock Trader's Almanac".

Rules (meta.json "rules"):
1. Hold 100% SPY from October of each midterm election year (2018, 2022, 2026) through December
   of the next year.
2. Hold cash in all other months. Decided at month-end, filled at the next close.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context


class Strategy(BaseStrategy):
    universe = ['SPY']
    rebalance = "M"
    lookback = 2

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        ahead = ctx.date + pd.offsets.MonthBegin(1)      # the month about to be held
        year = ahead.year % 4                            # 0 = election year, 2 = midterm year
        hold = year == 3 or (year == 2 and ahead.month >= 10)
        return None if hold == ("SPY" in ctx.holdings) else {"SPY": 1.0 if hold else 0.0}
