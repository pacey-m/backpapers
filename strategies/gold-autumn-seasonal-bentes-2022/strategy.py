"""Gold autumn seasonality.

Paper: Bentes, S. R., Gubareva, M. and Teplova, T. V. (2022), "The impact of
COVID-19 on gold seasonality", Applied Economics.
doi:10.1080/00036846.2022.2033681

Rules (meta.json "rules"):
1. At each month-end session, decide the target weight for the following month.
2. If the following calendar month is September, October or November, set the
   GC=F weight to +1.0 (long, 100% of NAV notional).
3. Otherwise set the weight to 0 (flat).
4. The strategy is expected to be out of the market about 75% of the time
   (9 months of the year).

Implementation notes
* The "following month" is the calendar month after the decision date's month.
  Decisions in August, September and October therefore go long, and all others
  are flat. The weight is a pure calendar rule, so prices are not used.
* The engine makes one forced first decision two sessions before 2018-01-01,
  which is not a month-end. The same rule applies there: it is in December, the
  following month is January, and the strategy is flat.
* Orders execute at the next session's close, which is the first session of the
  following month (the engine's EXEC_LAG).
* The weight is notional futures exposure. It needs no cash and pays no borrow
  rate.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "GC=F"
LONG_MONTHS = (9, 10, 11)  # September, October, November
LONG_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        next_month = ctx.date.month % 12 + 1
        weight = LONG_WEIGHT if next_month in LONG_MONTHS else 0.0
        return {TICKER: float(weight)}
