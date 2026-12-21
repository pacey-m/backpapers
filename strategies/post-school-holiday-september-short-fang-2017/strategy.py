"""Post-school-holiday September short on US equity index futures.

Paper: Fang, L. H., Lin, C. and Shao, Y. (2017), "School Holidays and Stock
Market Seasonality", Financial Management. doi:10.1111/fima.12182

Rules (meta.json "rules"):
1. Instruments: ES=F, NQ=F, RTY=F, YM=F, each with a weight of 25% of NAV in
   absolute terms.
2. Rebalance monthly, on the last session of each month.
3. On the last session of August, set the weight of each future to -0.25, so
   the total is short 100% notional.
4. On the last session of September, and at every other month-end, set all
   weights to 0 (flat).
5. Because trades fill at the next session's close, the short therefore runs
   from the first September session to the first October session.
6. Cash earns nothing. The strategy is expected to be out of the market (flat)
   about 11 months out of 12.

Implementation notes
* The signal depends only on the calendar (ctx.date and ctx.is_month_end); no
  prices are used, so lookback is kept small.
* The short is set only on the last session of August (is_month_end and the
  month is August). Every other decision, including the engine's one forced
  initial decision (two sessions before OOS_START, in December, not a
  month-end), returns all weights 0.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SHORT_MONTH_SIGNAL = 8  # decide at the end of August, short through September
WEIGHT = -0.25


class Strategy(BaseStrategy):
    universe = ["ES=F", "NQ=F", "RTY=F", "YM=F"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        go_short = ctx.is_month_end and ctx.date.month == SHORT_MONTH_SIGNAL
        w = WEIGHT if go_short else 0.0
        return {t: float(w) for t in self.universe}
