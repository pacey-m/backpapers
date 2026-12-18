"""Strong-calendar-months long in Russell 2000 and S&P 500 futures.

Paper: Dzhabarov, C. and Ziemba, W. T. (2010), "Do Seasonal Anomalies Still
Work?", The Journal of Portfolio Management 36(3), 93-104.
doi:10.3905/jpm.2010.36.3.093

Rules (meta.json "rules"):
1. Universe: RTY=F and ES=F, each with a 50% weight when invested.
2. Decision on the last session of each month, applied to the following
   calendar month.
3. If the next calendar month is December, January, April, July or November,
   set the weight of RTY=F to +0.5 and the weight of ES=F to +0.5.
4. Otherwise set both weights to 0 (cash, no interest earned).
5. No shorting and no leverage: gross exposure is 1.0 in strong months and 0
   in other months, so the strategy is out of the market about 7 of 12 months.
6. Trades execute at the next session's close under the engine's standard
   timing.

Implementation notes
* The signal uses only the calendar (ctx.date). Prices are not needed, so
  lookback is kept small.
* On a month-end decision, the target month is the calendar month after
  ctx.date's month.
* The engine makes one forced first decision two sessions before 2018-01-01,
  and that date is not a month-end. Those weights are held only until the
  month-end decision a few sessions later, so on such a date the rule is
  applied to the current month (the period the weights actually cover). This
  is the simplest reading.
* Because of the engine's one-session lag, each holding runs from the close
  of the first session of the month to the close of the first session of the
  next month.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

STRONG_MONTHS = {12, 1, 4, 7, 11}
WEIGHT = 0.5


class Strategy(BaseStrategy):
    universe = ["RTY=F", "ES=F"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month = ctx.date.month
        if ctx.is_month_end:
            target_month = month % 12 + 1
        else:
            target_month = month
        w = WEIGHT if target_month in STRONG_MONTHS else 0.0
        return {t: float(w) for t in self.universe}
