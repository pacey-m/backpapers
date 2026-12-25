"""Stock market timing on unexpected volatility.

Paper: Zakamulin, V. (2014), "Dynamic Asset Allocation Strategies Based on
Unexpected Volatility", The Journal of Alternative Investments 16(4).
doi:10.3905/jai.2014.16.4.037

Rules (meta.json "rules"):
1. Decide at each month-end (last NYSE session of the month), using only SPY
   closes up to and including that day.
2. Compute daily log returns of SPY from adjusted closes. For each complete
   calendar month m, compute realised volatility RV_m = sqrt(252 x mean of the
   squared daily log returns dated in month m). A month is complete only if the
   price window also contains the last close of the month before it. The
   decision month counts as complete on its month-end.
3. Take the natural logarithm of RV_m for the most recent 30 complete months
   (or all of them if fewer than 30, with a minimum of 24).
4. Fit by ordinary least squares, on those months only, the first-order
   autoregression ln RV_m = a + b x ln RV_(m-1) (29 observation pairs when 30
   months are available).
5. The unexpected volatility of the current month t is
   u_t = ln RV_t - (a + b x ln RV_(t-1)).
6. If u_t > 0 (volatility was higher than forecast), put 100% of NAV in BIL and
   0% in SPY.
7. If u_t <= 0, put 100% of NAV in SPY and 0% in BIL.
8. If fewer than 24 complete months are available, hold no position. No leverage
   and no short positions.
9. The strategy is expected to be out of the stock market in roughly 40% of
   months. (A description of the expected behaviour; nothing is enforced.)

Implementation notes
* The earliest calendar month in the window is never complete: the window holds
  no close from the month before it, so it is dropped.
* The engine's one forced initial decision, before OOS_START, is not a
  month-end. The unfinished month is then not "complete", so it is left out and
  the latest complete month stands in as month t.
* The residual u_t is in-sample: month t is one of the fitted pairs.
* If a realised volatility is zero (its log is undefined) or the regressor has
  no variation, no position is held.
* BIL is only traded; it is not used in the signal.
* lookback = 680 sessions covers 30 complete months plus the preceding close.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MAX_MONTHS = 30
MIN_MONTHS = 24
ANNUALISATION = 252.0


class Strategy(BaseStrategy):
    universe = ["SPY", "BIL"]
    rebalance = "M"
    lookback = 680

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        spy = prices["SPY"].dropna()
        if spy.empty:
            return {}

        returns = np.log(spy / spy.shift(1)).dropna()
        months = returns.index.to_period("M")
        complete = months > spy.index[0].to_period("M")
        if not ctx.is_month_end:
            complete = complete & (months < ctx.date.to_period("M"))

        mean_square = (returns[complete] ** 2).groupby(months[complete]).mean()
        rv = np.sqrt(ANNUALISATION * mean_square).iloc[-MAX_MONTHS:]
        if len(rv) < MIN_MONTHS or not bool((rv > 0.0).all()):
            return {}

        log_rv = np.log(rv.to_numpy(dtype=float))
        lagged = log_rv[:-1]
        current = log_rv[1:]
        lagged_dev = lagged - lagged.mean()
        denominator = float((lagged_dev ** 2).sum())
        if denominator <= 0.0:
            return {}

        slope = float((lagged_dev * (current - current.mean())).sum()) / denominator
        intercept = float(current.mean()) - slope * float(lagged.mean())
        surprise = float(log_rv[-1]) - (intercept + slope * float(log_rv[-2]))
        if not math.isfinite(surprise):
            return {}

        if surprise > 0.0:
            return {"SPY": 0.0, "BIL": 1.0}
        return {"SPY": 1.0, "BIL": 0.0}
