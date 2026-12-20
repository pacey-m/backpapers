"""Halloween effect on Vietnam equities (VNM ETF).

Paper: Friday, H. S. and Hoang, N. (2015), "Seasonality in the Vietnam Stock
Index", The International Journal of Business and Finance Research 9(1).

Rules (meta.json "rules"):
1. Universe: VNM only. Decisions are made at each month-end (last NYSE session
   of the month).
2. At the last session of October, set the VNM weight to +1.0 (fully long).
3. Keep the weight at +1.0 through the month-ends of November, December,
   January, February and March.
4. At the last session of April, set the weight to 0 (cash, no interest earned).
5. Keep the weight at 0 through the month-ends of May, June, July, August and
   September.
6. In other words, the target weight at a month-end is +1.0 if that month is
   October, November, December, January, February or March, and 0 otherwise.
7. Expected to be out of the market about half the time.

Implementation notes
* The signal is the calendar month of the decision date (ctx.date); prices are
  not used. The order executes at the next session's close (engine EXEC_LAG).
* Following rule 6, the target weight (+1.0 or 0) is returned at every
  month-end, so a long position that drifted from 1.0 during the month is
  reset to exactly 1.0 at each month-end.
* The engine's forced first decision (two sessions before OOS_START) is not a
  month-end; the same month rule is applied to its date (December, so long).
* lookback is minimal because no price history is needed.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "VNM"
LONG_MONTHS = frozenset({10, 11, 12, 1, 2, 3})
LONG_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["VNM"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        in_season = int(ctx.date.month) in LONG_MONTHS
        return {TICKER: LONG_WEIGHT if in_season else 0.0}
