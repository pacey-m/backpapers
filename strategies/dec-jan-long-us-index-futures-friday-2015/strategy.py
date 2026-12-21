"""December-January long on US equity index futures.

Paper: Friday, H. S. and Bo, N. (2015), "Seasonality in the Thai Stock Index",
Global Economy and Finance Journal. doi:10.21102/gefj.2015.03.81.08

Rules (meta.json "rules"):
1. Universe: ES=F, NQ=F and RTY=F, each with a fixed 1/3 weight when invested.
2. Rebalance monthly on the last session of each month.
3. If the decision month is November or December, set the weight to +1/3 on
   each future (total +1.0). The position then covers the following December
   or January.
4. In every other month, set all weights to 0 (flat).
5. The position is therefore held from the end of November through the end of
   January. It is flat about ten months of the year.
6. No leverage, no shorts, no stops.

Implementation notes
* The decision month is the calendar month of ctx.date. The signal uses no
  prices, so lookback is minimal.
* The engine's one forced initial decision (two sessions before 2018-01-01) is
  in late December, not a month-end. Rule 3 applies to it as written: the
  decision month is December, so it goes long and holds through January 2018.
* Weights are notional futures exposure. Between month-ends they drift with
  prices; the engine does not re-normalise them.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_MONTHS = (11, 12)
WEIGHT = 1.0 / 3.0


class Strategy(BaseStrategy):
    universe = ["ES=F", "NQ=F", "RTY=F"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        w = WEIGHT if ctx.date.month in LONG_MONTHS else 0.0
        return {t: float(w) for t in self.universe}
