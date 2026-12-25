"""Gold momentum signal on commodity currencies.

Paper: Ranson, R. D. (2016), "Some Empirical Foundations for Tactical Asset
Allocation", The Journal of Wealth Management 19(3). doi:10.3905/jwm.2016.19.3.062

Rules (meta.json "rules"):
1. On the last session of each month, take the adjusted close of gold futures
   (GC=F) at this month-end and at the month-end 12 months earlier.
2. The signal is the 12-month return of GC=F: the current month-end close divided
   by the close 12 month-ends earlier, minus 1. Because the series is
   back-adjusted, only this ratio is used, never the price level.
3. If the signal is positive, set target weights of +1/3 each in 6A=F, 6N=F and
   6C=F (long the Australian, New Zealand and Canadian dollars against the US
   dollar).
4. If the signal is negative, set target weights of -1/3 each in 6A=F, 6N=F and
   6C=F (short all three against the US dollar).
5. If the signal is exactly zero, or fewer than 13 month-end closes of GC=F are
   available, hold no position.
6. GC=F is used only as a signal and always has weight 0. Gross notional exposure
   is 100% of NAV when invested, and positions are reset to the target weights at
   each month-end.

Implementation notes
* Month-end closes are the last available close of each calendar month in the
  window. The decision date is the current month-end. (On the engine's forced
  initial decision, which is not a month-end, the latest close stands in for it.)
* If GC=F is missing for either of the two months compared, all weights are 0.
* A currency future with no price on the decision date gets weight 0. The others
  stay at 1/3 and are not rescaled, so gross exposure is then below 100%.
* lookback = 300 sessions always contains the 13 month-ends needed.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL_TICKER = "GC=F"
CURRENCIES = ["6A=F", "6N=F", "6C=F"]
LOOKBACK_MONTHS = 12
SLICE = 1.0 / 3.0


class Strategy(BaseStrategy):
    universe = ["GC=F", "6A=F", "6N=F", "6C=F"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}

        month_end = prices[SIGNAL_TICKER].groupby(prices.index.to_period("M")).last()
        if len(month_end) < LOOKBACK_MONTHS + 1:
            return flat

        current = float(month_end.iloc[-1])
        past = float(month_end.iloc[-1 - LOOKBACK_MONTHS])
        if not (math.isfinite(current) and math.isfinite(past)) or past == 0.0:
            return flat

        signal = current / past - 1.0
        if signal == 0.0:
            return flat
        target = SLICE if signal > 0.0 else -SLICE

        today = prices.iloc[-1]
        for ticker in CURRENCIES:
            if math.isfinite(float(today[ticker])):
                flat[ticker] = target
        return flat
