"""Implied skewness market timing with the CBOE SKEW index.

Paper: Van Appel, V. and Maré, E. (2022), "Determining safe retirement
withdrawal rates using forward-looking distributions", South African Journal of
Science 118(3/4). doi:10.17159/sajs.2022/11933

Rules (meta.json "rules"):
1. Decide once a month, at the close of the last session of each month. The new
   weight is traded by the engine at the next session's close and held until the
   next monthly decision.
2. Take the month-end value of ^SKEW for the current month and for the previous
   calendar month: in each case the last available ^SKEW close within that
   month, on or before the decision date.
3. The CBOE SKEW index equals 100 minus 10 times the risk-neutral skewness, so
   implied skewness has risen exactly when ^SKEW has fallen.
4. If the current month-end ^SKEW is strictly lower than the previous month-end
   ^SKEW, set SPY to a weight of 1.0 (100% of NAV).
5. Otherwise (^SKEW higher or unchanged), set SPY to 0 and hold everything in
   cash, which earns nothing. No short positions and no leverage.
6. If either month-end value is missing, hold cash.
7. ^SKEW is never traded (weight always 0). The strategy is expected to be out
   of the market about half of the time.

Implementation notes
* Missing ^SKEW closes are dropped before taking the last value of each calendar
  month, so no value is carried from one month into another.
* The engine's one forced initial decision is not a month-end; there the latest
  ^SKEW close of the decision date's month stands in for its month-end value.
* lookback = 70 sessions always covers the current and the previous calendar
  month.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TRADED = "SPY"
SIGNAL = "^SKEW"
INVESTED_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["SPY", "^SKEW"]
    rebalance = "M"
    lookback = 70

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        skew = prices[SIGNAL].dropna()
        month_end = skew.groupby(skew.index.to_period("M")).last()

        current = ctx.date.to_period("M")
        previous = current - 1

        weight = 0.0
        if current in month_end.index and previous in month_end.index:
            if month_end[current] < month_end[previous]:
                weight = INVESTED_WEIGHT
        return {TRADED: weight, SIGNAL: 0.0}
