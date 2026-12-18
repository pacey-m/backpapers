"""January barometer on S&P 500 and Russell 2000 futures.

Paper: Dzhabarov, C. and Ziemba, W. T. (2010), "Do Seasonal Anomalies Still
Work?", The Journal of Portfolio Management 36(3), 93-104.
doi:10.3905/jpm.2010.36.3.093

Rules (meta.json "rules"):
1. Decisions are made at each month-end (last NYSE session of the month) using
   daily closes of ES=F and RTY=F.
2. Each future has a target weight of 0.5 of NAV when its signal is on, and 0
   otherwise. Cash earns nothing.
3. January return of an index = close on the last session of January divided by
   close on the last session of the previous December, minus 1.
4. At a January month-end: set the weight to 0.5 if that January return is
   greater than 0, otherwise 0.
5. At a February to November month-end: keep the same decision as at the end of
   that year's January, recomputed from the price history (0.5 if the January
   return was positive, else 0).
6. At a December month-end: set both weights to 0. The December exposure
   persists until the next session's close because of the execution lag, and
   the position stays flat through the next January until the new signal is
   known.
7. Each future is judged on its own January return, so the two weights can
   differ.
8. Expected to be out of each index in roughly a third of years, for eleven
   months at a time.

Implementation notes
* Month-end closes are the last close of each calendar month in the window.
  Every month in the window before the current one is complete, so its last row
  is its last session; at a January month-end the decision date's close is the
  January close.
* The decision is driven by the calendar month of the decision date. Any
  December decision returns 0 for both. A January decision that is not a
  month-end (only possible for the engine's forced first decision) returns 0,
  because the January signal is not yet known.
* The engine's forced first decision falls in late December 2017, so the
  strategy starts flat, consistent with rule 6.
* If the previous December or the current January is missing from the window,
  or the return is not finite, that future gets 0.
* At each Feb-Nov month-end the 0.5 target is re-sent, so positions are reset
  to exactly 0.5 of NAV monthly (the simplest reading of "target weight").
* lookback = 260 sessions covers the previous December's last session from a
  November month-end (about 232 sessions back).
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

WEIGHT_ON = 0.5


class Strategy(BaseStrategy):
    universe = ["ES=F", "RTY=F"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}
        year, month = ctx.date.year, ctx.date.month
        if month == 12:
            return flat
        if month == 1 and not ctx.is_month_end:
            return flat

        month_end = prices.groupby(prices.index.to_period("M")).last()
        dec = pd.Period(year=year - 1, month=12, freq="M")
        jan = pd.Period(year=year, month=1, freq="M")
        if dec not in month_end.index or jan not in month_end.index:
            return flat

        out: dict[str, float] = {}
        for t in self.universe:
            dec_close = float(month_end.loc[dec, t])
            jan_close = float(month_end.loc[jan, t])
            if not (math.isfinite(dec_close) and math.isfinite(jan_close)) or dec_close <= 0.0:
                out[t] = 0.0
                continue
            jan_ret = jan_close / dec_close - 1.0
            out[t] = WEIGHT_ON if (math.isfinite(jan_ret) and jan_ret > 0.0) else 0.0
        return out
