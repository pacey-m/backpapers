"""One-month trend across asset classes (winners repeat, losers repeat).

Paper: Brown, R. (2022), "Winners Repeat, Losers Repeat", The Journal of
Investing. doi:10.3905/joi.2022.1.226

Rules (meta.json "rules"):
1. Universe: SPY, EFA, IEF, BWX, DBC and UUP. Each has a slice of 1/6 of NAV.
2. Decide on the last session of each month.
3. For each ETF, take the adjusted closing price on the last session of the
   current month and on the last session of the previous month, and compute the
   one-month return as current / previous - 1.
4. If the one-month return is positive, set the ETF's weight to +1/6 (long). If
   it is negative, set the weight to -1/6 (short).
5. If the return is exactly zero, or either month-end price is missing, set that
   ETF's weight to 0. The other slices stay at 1/6 and are not rescaled.
6. Gross exposure is therefore at most 1. There is no volatility scaling,
   leverage or other filter. Positions are held until the next month-end
   decision.

Implementation notes
* The current month-end close is the last row of ``prices`` (the decision date).
  The previous month-end close is the last row dated in an earlier calendar month.
* The engine's one forced initial decision, two sessions before OOS_START, is
  not a month-end; there the latest close stands in for the current month-end.
* lookback = 50 sessions always reaches back to the previous month-end.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SLICE = 1.0 / 6.0


class Strategy(BaseStrategy):
    universe = ["SPY", "EFA", "IEF", "BWX", "DBC", "UUP"]
    rebalance = "M"
    lookback = 50

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        months = prices.index.to_period("M")
        earlier = prices.loc[months < months[-1]]
        target = {ticker: 0.0 for ticker in self.universe}
        if earlier.empty:
            return target

        current = prices.iloc[-1]
        previous = earlier.iloc[-1]
        for ticker in self.universe:
            # A missing price gives a NaN return, which fails both comparisons.
            one_month = current[ticker] / previous[ticker] - 1.0
            if one_month > 0.0:
                target[ticker] = SLICE
            elif one_month < 0.0:
                target[ticker] = -SLICE
        return target
