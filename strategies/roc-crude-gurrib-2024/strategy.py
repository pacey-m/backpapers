"""14-month rate-of-change extremes in WTI crude oil futures.

Paper: Gurrib, I., Starkova, O. and Hamdan, D. (2024), "Trading Momentum in the
U.S. Crude Oil Futures Market", International Journal of Energy Economics and
Policy 14(5), 593-604. doi:10.32479/ijeep.16520

Rules (meta.json "rules"):
1. Trade only WTI crude oil futures (CL=F). At the last session of each month,
   take the month-end closes of the back-adjusted futures series (the last close
   of each calendar month).
2. Compute the 14-month rate of change: ROC(t) = P(t) / P(t-14) - 1, where P(t)
   is the current month-end close and P(t-14) is the month-end close 14 months
   earlier.
3. Signals are read at month-end against fixed levels of -40% and +40%. A buy
   signal occurs when ROC crosses under -40% (previous month's ROC >= -0.40 and
   current ROC < -0.40). A sell signal occurs when ROC crosses over +40%
   (previous month's ROC <= +0.40 and current ROC > +0.40). The exact
   inequalities are our choice.
4. Every signal opens its own trade of one unit, equal to 100% of NAV in
   notional (the size is our choice): long for a buy signal, short for a sell
   signal. An opposite signal closes all open units and, at the same time, opens
   one unit in the new direction. Units are held through all months without an
   opposite signal.
5. A signal in the same direction as the units already open adds another unit,
   so two buy signals in a row give +200% and two sell signals give -200%. At
   most two units are held (the engine's exposure limit), so a third or later
   signal in a row changes nothing. Before the first signal in the available
   history the weight is 0 (our choice). The units are rebuilt from all signals
   in the history up to the decision date, and the target weight (direction
   times number of units) is returned at every month-end.

Implementation notes
* expanding = True: the unit count is rebuilt from the whole price history at
  every decision, so signals from before the backtest set the opening position.
* Month-end closes are the last non-missing close of each calendar month.
* Signals are read at month-ends only. On a decision date that is not a
  month-end (the engine's forced initial decision), the unfinished month is left
  out, so the position is the one set at the last completed month-end.
* A ROC already beyond a level without an observed crossing gives no signal.
* Only price ratios are used, never price levels.
* lookback = 340 sessions covers the 16 month-ends needed for the first possible
  crossing (ROC in two consecutive months).
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "CL=F"
ROC_MONTHS = 14
BUY_LEVEL = -0.40
SELL_LEVEL = 0.40
UNIT_WEIGHT = 1.0
MAX_UNITS = 2


class Strategy(BaseStrategy):
    universe = ["CL=F"]
    rebalance = "M"
    lookback = 340
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices[TICKER].dropna()
        month_end = close.groupby(close.index.to_period("M")).last()
        if not ctx.is_month_end:
            month_end = month_end[month_end.index < ctx.date.to_period("M")]
        roc = (month_end / month_end.shift(ROC_MONTHS) - 1.0).dropna().to_numpy()

        units = 0  # signed number of open units
        for previous, current in zip(roc[:-1], roc[1:]):
            if previous >= BUY_LEVEL and current < BUY_LEVEL:
                units = 1 if units <= 0 else min(units + 1, MAX_UNITS)
            elif previous <= SELL_LEVEL and current > SELL_LEVEL:
                units = -1 if units >= 0 else max(units - 1, -MAX_UNITS)

        return {TICKER: float(units * UNIT_WEIGHT)}
