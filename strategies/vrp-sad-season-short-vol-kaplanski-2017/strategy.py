"""Seasonal variance risk premium: short volatility in autumn-winter.

Paper: Kaplanski, G. and Levy, H. (2017), "Seasonality in Perceived Risk: A
Sentiment Effect", Quarterly Journal of Finance. doi:10.1142/s2010139216500154

Rules (meta.json "rules"):
1. Decide at each month-end, on the last NYSE session of the month.
2. If the month just ending is September, October, November, December, January
   or February, the coming month is October through March. In that case set the
   SVXY weight to +1.0.
3. Otherwise (month ending March through August) set the SVXY weight to 0, so
   the strategy is in cash. It is therefore out of the market about half the time.
4. No shorting and no leverage. Cash earns nothing.

Implementation notes
* "The month just ending" is the calendar month of the decision date
  (ctx.date). The engine's one forced initial decision, two sessions before
  OOS_START, is not a month-end; the same rule is applied to its month there.
* The signal uses the calendar only; prices are not needed, so lookback is small.
* The weight is re-sent at every month-end; when it is unchanged the engine
  only trades back the drift (none for a single fully invested or flat slot).
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

IN_SEASON_MONTHS = {9, 10, 11, 12, 1, 2}  # month ending -> hold during Oct-Mar
WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["SVXY"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month = int(ctx.date.month)
        return {"SVXY": WEIGHT if month in IN_SEASON_MONTHS else 0.0}
