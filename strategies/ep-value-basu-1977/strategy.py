"""Low versus high price-earnings stocks (value-growth ETF proxy).

Paper: Basu, S. (1977), "Investment Performance of Common Stocks in Relation to
Their Price-Earnings Ratios: A Test of the Efficient Market Hypothesis", The
Journal of Finance 32(3), 663-682. doi:10.2307/2326304

Rules (meta.json "rules"):
1. The traded instruments are RPV (value leg, standing in for low price-earnings
   stocks) and RPG (growth leg, standing in for high price-earnings stocks).
2. At the last session of each month, set the target weight of RPV to +1.0 (100%
   of NAV long) and of RPG to -1.0 (100% of NAV short), for a gross exposure of 2
   and a net exposure of 0.
3. No price signal or timing filter is applied: the spread is held at all times
   and both legs are reset to these weights every month.
4. If either ETF has no price on the decision date, hold no position in both.

Implementation notes
* "Has no price" means the ETF's value in the last row of ``prices`` (the
  decision date) is missing. In that case both target weights are 0.
* The engine's one forced initial decision, two sessions before OOS_START, is not
  a month-end; the same weights are set there so the spread is held from the start.
* No history is needed, so lookback = 1.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

VALUE_ETF = "RPV"
GROWTH_ETF = "RPG"
VALUE_WEIGHT = 1.0
GROWTH_WEIGHT = -1.0


class Strategy(BaseStrategy):
    universe = ["RPV", "RPG"]
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices.iloc[-1]
        if pd.isna(close[VALUE_ETF]) or pd.isna(close[GROWTH_ETF]):
            return {VALUE_ETF: 0.0, GROWTH_ETF: 0.0}
        return {VALUE_ETF: VALUE_WEIGHT, GROWTH_ETF: GROWTH_WEIGHT}
