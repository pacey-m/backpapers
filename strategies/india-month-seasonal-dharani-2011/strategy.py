"""India month-of-year seasonality (Nifty Shariah study).

Paper: Dharani, M. and Natarajan, P. (2011), "Seasonal Anomalies between S&P CNX
Nifty Shariah Index and S&P CNX Nifty Index in India", Journal of Social and
Development Sciences 1(3), 101-108. doi:10.22610/jsds.v1i3.633

Rules (meta.json "rules"):
1. At each month-end session, decide the position for the following calendar
   month using the month number of that following month.
2. If the following month is January, February, March, April, October or
   December, hold INDA at a weight of +1.0.
3. If the following month is May, June, July, August, September or November,
   hold cash (weight 0).
4. No shorting and no leverage. Expected to be invested about 6 of 12 months
   and out the other half of the time.

Implementation notes
* The decision is made on the last NYSE session of each month, and the target
  month is the next calendar month after ctx.date. With the engine's one-session
  execution lag, the trade fills at the close of the first session of that month.
* The engine's one forced initial decision (two sessions before OOS_START) is not
  a month-end. Its trade fills within the current month and lasts only until the
  next month-end decision, so there the current calendar month decides the
  position. This is the simplest reading, since the rules do not cover this case.
* The rule needs no price history. A small lookback is enough.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "INDA"
INVESTED_MONTHS = {1, 2, 3, 4, 10, 12}
WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month = int(ctx.date.month)
        if ctx.is_month_end:
            month = month % 12 + 1  # the following calendar month
        return {TICKER: WEIGHT if month in INVESTED_MONTHS else 0.0}
