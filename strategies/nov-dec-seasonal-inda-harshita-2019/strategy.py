"""November-December seasonal long in Indian equities.

Paper: Harshita, H., Singh, S. and Yadav, S. S. (2019), "Unique Calendar
Effects in the Indian Stock Market: Evidence and Explanations", Journal of
Emerging Market Finance. doi:10.1177/0972652719831549

Rules (meta.json "rules"):
1. Decision at each month-end (last NYSE session of the month), using INDA's
   close.
2. If the month just ending is October or November, set INDA weight to 1.0, so
   the position covers the whole of November and December.
3. At every other month-end, set INDA weight to 0 and hold cash, which earns
   nothing.
4. Trades execute at the next session's close, per the engine.
5. The strategy is out of the market about 10 months of 12 (about 83% of the
   time).

Implementation notes
* "The month just ending" is the calendar month of the decision date
  ``ctx.date``. Weight 1.0 if it is October or November, else 0.
* The engine's one forced initial decision (two sessions before OOS_START, late
  December) is not a month-end; the same rule applies to its month (December),
  so the portfolio starts in cash.
* The signal uses only the calendar, so the price window is not needed;
  lookback is kept small.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "INDA"
HOLD_AFTER_MONTHS = (10, 11)  # month-ends of October and November
WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["INDA"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if ctx.date.month in HOLD_AFTER_MONTHS:
            return {TICKER: WEIGHT}
        return {TICKER: 0.0}
