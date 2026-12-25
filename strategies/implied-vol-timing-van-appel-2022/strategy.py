"""Equity timing on falling option-implied volatility.

Paper: Van Appel, V. and Maré, E. (2022), "Determining safe retirement
withdrawal rates using forward-looking distributions", South African Journal of
Science 118(3/4). doi:10.17159/sajs.2022/11933

Rules (meta.json "rules"):
1. On the last trading session of each month, take the closing level of ^VIX on
   that day and its closing level on the last trading session of the previous
   month.
2. If the current month-end VIX close is strictly lower than the previous
   month-end close, set the SPY weight to 100% of NAV for the coming month.
3. Otherwise (VIX higher or unchanged), set the SPY weight to 0% and hold
   everything in cash. No short positions are taken.
4. ^VIX is a signal only and always has weight 0. If either month-end VIX value
   is missing, hold cash.
5. The strategy is expected to be out of the market roughly half of the months.

Implementation notes
* A month-end VIX value is the last available ^VIX close within that calendar
  month. The current month is the decision date's month, and it is compared with
  the calendar month immediately before it. A month with no ^VIX close at all
  counts as missing.
* The engine's one forced initial decision is not a month-end; there the latest
  close stands in for the current month-end close.
* Rule 5 describes the expected behaviour and adds no condition.
* lookback = 60 sessions always reaches the previous month's last session.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TRADED = "SPY"
SIGNAL = "^VIX"
INVESTED_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["SPY", "^VIX"]
    rebalance = "M"
    lookback = 60

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices[SIGNAL].groupby(prices.index.to_period("M")).last()
        this_month = ctx.date.to_period("M")
        current = month_end.get(this_month, float("nan"))
        previous = month_end.get(this_month - 1, float("nan"))
        # A comparison with NaN is False, so a missing value means cash.
        falling = bool(current < previous)
        return {TRADED: INVESTED_WEIGHT if falling else 0.0, SIGNAL: 0.0}
