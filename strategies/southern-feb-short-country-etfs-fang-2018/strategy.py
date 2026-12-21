"""Southern Hemisphere February short after the summer school break.

Paper: Fang, L. H., Lin, C. and Shao, Y. (2018), "School Holidays and Stock
Market Seasonality", Financial Management. doi:10.1111/fima.12182

Rules (meta.json "rules"):
1. Universe: EWA, EZA, EWZ. Rebalance monthly, deciding on the last session of
   each month.
2. On the last session of January, set target weights to -1/3 each for EWA, EZA
   and EWZ (short, gross exposure 1.0). The engine fills this at the next
   session's close.
3. On the last session of each other month, hold the position through
   February's decision: keep -1/3 each when the decision date falls in January,
   and on the last session of February set all weights to 0.
4. On the last session of every month other than January, target weights are 0
   for all three ETFs, so the strategy is flat from March to January. In total
   it is short for about 1 month of 12 and flat the other 11.
5. No leverage beyond gross 1.0 and no signal other than the calendar month.
   Uninvested cash earns nothing.

Implementation notes
* The month is the calendar month of the decision date (ctx.date). January
  gives -1/3 on each ETF; every other month, February included, gives 0. Rule 3
  is read as restating this: the January short is held between decisions and
  closed by the February month-end decision.
* The engine's forced first decision (late December 2017) is not a month-end;
  it falls in December, so the strategy starts flat.
* Prices are not used; lookback is kept minimal.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SHORT_MONTH_DECISION = 1  # decide in January -> short through February
WEIGHT = -1.0 / 3.0


class Strategy(BaseStrategy):
    universe = ["EWA", "EZA", "EWZ"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        w = WEIGHT if ctx.date.month == SHORT_MONTH_DECISION else 0.0
        return {t: float(w) for t in self.universe}
