"""Fed policy regime switch between stocks and Treasuries.

Paper: Grant, J. L. and Trahan, E. A. (2024), "Presidential Elections and Asset
Returns: An Update and Extension for Active Investors", The Journal of Wealth
Management. doi:10.3905/jwm.2024.1.248

Rules (meta.json "rules"):
1. Decide on the last session of each month.
2. Take the month-end closing value of ^IRX (the 13-week T-bill yield, in
   percent) for the current month and for the month-end six months earlier. If
   ^IRX has no value on a month-end session, use its most recent earlier value.
3. Compute the change as the current month-end yield minus the yield six
   month-ends earlier. Use a simple difference, not a ratio.
4. If the change is strictly below zero (expansive policy), hold 100% SPY and
   0% IEF.
5. If the change is zero or positive (restrictive policy), hold 100% IEF and
   0% SPY.
6. ^IRX is never traded: its weight is always 0.
7. If either of the two month-end yields is unavailable, hold no position.
8. The rule is expected to be out of the stock market (in IEF) roughly half of
   the time or more.

Implementation notes
* ^IRX is forward-filled before taking the last row of each calendar month, so a
  missing month-end value is replaced by the most recent earlier one.
* The engine's one forced initial decision, two sessions before OOS_START, is not
  a month-end; there the latest yield stands in for the current month-end value.
* Rule 8 describes the expected behaviour and is not a trading condition, so
  nothing enforces it.
* lookback = 160 sessions always reaches the month-end six months earlier.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL = "^IRX"
STOCKS = "SPY"
BONDS = "IEF"
CHANGE_MONTHS = 6


class Strategy(BaseStrategy):
    universe = ["SPY", "IEF", "^IRX"]
    rebalance = "M"
    lookback = 160

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        yields = prices[SIGNAL].ffill()
        month_end = yields.groupby(yields.index.to_period("M")).last()
        flat = {STOCKS: 0.0, BONDS: 0.0, SIGNAL: 0.0}

        if len(month_end) <= CHANGE_MONTHS:
            return flat
        current = month_end.iloc[-1]
        earlier = month_end.iloc[-1 - CHANGE_MONTHS]
        if pd.isna(current) or pd.isna(earlier):
            return flat

        if float(current) - float(earlier) < 0.0:
            return {STOCKS: 1.0, BONDS: 0.0, SIGNAL: 0.0}
        return {STOCKS: 0.0, BONDS: 1.0, SIGNAL: 0.0}
