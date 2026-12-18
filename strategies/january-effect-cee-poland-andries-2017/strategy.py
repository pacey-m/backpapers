"""January effect in Central and Eastern Europe (Poland ETF).

Paper: Andries, A. M., Ihnatov, I. and Sprincean, N. (2017), "Do Seasonal
Anomalies Still Exist in Central and Eastern European Countries? A Conditional
Variance Approach", Romanian Journal of Economic Forecasting 20(4), 60-83.

Rules (meta.json "rules"):
1. Universe: the single ETF EPOL. Rebalance on the last NYSE session of each
   month (rebalance M).
2. At the last session of December, set the target weight of EPOL to +1.0 (the
   order fills at the next session's close, i.e. the first January session).
3. At the last session of January, set the target weight to 0 (cash). At the
   month-end of every other month, keep the weight at 0.
4. Expected exposure: about 1 month in 12 (roughly 8% of the time invested);
   the rest of the capital stays in cash earning nothing.
5. No leverage, no shorts.

Implementation notes
* The month is the calendar month of the decision date's session, not of the
  execution date.
* The engine's one forced initial decision (two sessions before 2018-01-01) falls
  in late December but is not a month-end. Rule 2 says to enter at the *last*
  session of December, so that decision returns 0 (cash) and the real
  December month-end decision a session later makes the entry. Only an actual
  December month-end sets the weight to 1.0.
* lookback is minimal: the rule uses no price history.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "EPOL"
ENTRY_MONTH = 12  # December month-end: buy, held through January
WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        invest = ctx.is_month_end and ctx.date.month == ENTRY_MONTH
        return {TICKER: WEIGHT if invest else 0.0}
