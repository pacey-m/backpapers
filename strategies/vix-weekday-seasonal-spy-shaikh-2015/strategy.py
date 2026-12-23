"""Weekday implied-volatility seasonality: hold SPY through the mid-to-late week.

Paper: Shaikh, I. and Padhi, P. (2015), "On the relationship between implied
volatility index and equity index returns", Journal of Economic Studies.
doi:10.1108/jes-12-2013-0198

Rules (meta.json "rules"):
1. Run on every NYSE session (daily rebalance) and trade SPY only.
2. Target weight on SPY by the weekday of the decision date: Monday = 1.0,
   Tuesday = 1.0, Wednesday = 1.0, Thursday = 0.0, Friday = 0.0.
3. Because orders fill at the next session's close, this holds SPY from
   Tuesday's close to Friday's close, capturing Wednesday, Thursday and Friday
   returns. It is in cash from Friday's close to Tuesday's close, about 40% of
   the time.
4. If a holiday shifts the sessions, use the weekday of the decision session as
   given. Uninvested cash earns nothing.

Implementation notes
* The weight depends only on ctx.date's weekday (pandas day_of_week: Monday = 0).
  No price signal is used; prices are not read.
* The target weight is returned on every session, as rule 2 states. While fully
  invested there is no cash, so the SPY weight stays at 1.0 and the repeated
  target trades essentially nothing.
* The engine's forced first decision uses its own weekday like any other session.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

# Target SPY weight by weekday of the decision date (Monday = 0 ... Friday = 4).
WEEKDAY_WEIGHT = {0: 1.0, 1: 1.0, 2: 1.0, 3: 0.0, 4: 0.0}


class Strategy(BaseStrategy):
    universe = ["SPY"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        weekday = int(pd.Timestamp(ctx.date).day_of_week)
        return {"SPY": float(WEEKDAY_WEIGHT.get(weekday, 0.0))}
