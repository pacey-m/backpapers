"""Static index allocation minus tactical allocation funds.

Paper: McCarthy, J. and Tower, E. (2021), "Static Indexing Beats Tactical Asset
Allocation", The Journal of Index Investing. doi:10.3905/jii.2021.1.100

Rules (meta.json "rules"):
1. Rebalance on the last session of each month.
2. Set the long leg to +100% of NAV in AOR, the static index allocation
   portfolio.
3. Set the short leg to -100% of NAV in total, split equally among the tactical
   allocation ETFs GAL and GMOM (-50% each).
4. If one of the two tactical ETFs has no price on the decision date, put the
   whole -100% short on the other. If neither has a price, or AOR has none, hold
   no positions.
5. No signal or lookback is used. Gross exposure is 200% and net exposure is zero
   at each rebalance; weights drift between rebalances.

Implementation notes
* "Has a price" means a non-NaN close in the decision date's row, so lookback = 1.
* "Hold no positions" is read as a target weight of zero for all three ETFs,
  which closes anything held.
* The engine's one forced initial decision, two sessions before OOS_START, is not
  a month-end; the same target weights are set there.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

STATIC = "AOR"
TACTICAL = ("GAL", "GMOM")
LONG_WEIGHT = 1.0
SHORT_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["AOR", "GAL", "GMOM"]
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices.iloc[-1]
        target = {ticker: 0.0 for ticker in self.universe}
        shorts = [ticker for ticker in TACTICAL if pd.notna(close[ticker])]
        if pd.isna(close[STATIC]) or not shorts:
            return target
        target[STATIC] = LONG_WEIGHT
        for ticker in shorts:
            target[ticker] = -SHORT_WEIGHT / len(shorts)
        return target
