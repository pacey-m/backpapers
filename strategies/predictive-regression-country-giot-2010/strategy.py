"""Stock market timing with a relative T-bill yield predictive regression.

Paper: Giot, P. and Petitjean, M. J. K. (2011), "On the statistical and economic
performance of stock return predictive regression models: an international
perspective", Quantitative Finance. doi:10.1080/14697680903468971

Rules (meta.json "rules"):
1. Decide at the last session of each month. The only traded assets are SPY
   (stocks) and BIL (the risk-free instrument). ^IRX is a signal only and always
   has weight 0.
2. Take month-end values as the last available session of each calendar month in
   the history window. The predictor z_t is the month-end ^IRX yield (percent,
   level, no log) minus the simple average of the last 12 month-end ^IRX yields,
   including the current one (our choice to include it).
3. The stock return y_t is the log of SPY's adjusted month-end close divided by
   the previous month-end close. The one-month risk-free return known at
   month-end t is i_t = ln(1 + ^IRX_t / 100 / 12). Both are nominal because no
   price index is available.
4. Estimate by ordinary least squares, with no small-sample bias correction:
   y_(s+1) = alpha + beta * z_s + gamma * y_s + error. This is the one-month
   horizon, with the current month's stock return as a control.
5. Use every month s in the history window for which z_s, y_s and y_(s+1) are
   all known by the decision date. The paper uses a recursive (expanding) window
   starting with 100 months; the engine's history limit leaves about 21
   observations, so the window here is in effect rolling. Require at least 15
   observations (our choice); otherwise hold BIL.
6. The theory says beta should be negative. If the estimate is positive, set beta
   to 0 and keep alpha and gamma as estimated. The forecast is
   f = alpha + beta * z_t + gamma * y_t. A forecast equity premium f - i_t below
   zero is truncated to zero.
7. If f > i_t, hold 100% SPY. Otherwise (including a zero premium after
   truncation, our choice for ties) hold 100% BIL. There is no leverage or
   shorting. The paper does not report how often the rule is out of stocks.

Implementation notes
* ^IRX is forward-filled over gaps before month-end values are taken.
* The first month in the window may be partial; its last session is still a valid
  month-end. The decision date's row is the current month's value. (The engine's
  one forced initial decision, two sessions before OOS_START, is not a
  month-end; there the latest close stands in for it.)
* lookback = 700 sessions (about 33 month-ends) gives a little over 20
  regression observations.
* Truncating the premium at zero and then requiring it to be strictly positive is
  the same as requiring f > i_t.
* If the current z_t or y_t is unavailable, BIL is held.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

STOCK = "SPY"
BILL = "BIL"
YIELD = "^IRX"
AVERAGE_MONTHS = 12
MIN_OBSERVATIONS = 15


class Strategy(BaseStrategy):
    universe = ["SPY", "BIL", "^IRX"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        in_stocks = self._premium(prices) > 0.0
        return {
            STOCK: 1.0 if in_stocks else 0.0,
            BILL: 0.0 if in_stocks else 1.0,
            YIELD: 0.0,
        }

    def _premium(self, prices: pd.DataFrame) -> float:
        """Forecast equity premium f - i_t, truncated at zero (0 if no forecast)."""
        month = prices.index.to_period("M")
        irx = prices[YIELD].ffill().groupby(month).last()
        spy = prices[STOCK].groupby(month).last()

        z = irx - irx.rolling(AVERAGE_MONTHS).mean()
        y = np.log(spy / spy.shift(1))

        sample = pd.DataFrame({"z": z, "y": y, "y_next": y.shift(-1)}).dropna()
        if len(sample) < MIN_OBSERVATIONS:
            return 0.0

        z_now = float(z.iloc[-1])
        y_now = float(y.iloc[-1])
        irx_now = float(irx.iloc[-1])
        if not (math.isfinite(z_now) and math.isfinite(y_now) and math.isfinite(irx_now)):
            return 0.0

        design = np.column_stack(
            [np.ones(len(sample)), sample["z"].to_numpy(), sample["y"].to_numpy()]
        )
        coef = np.linalg.lstsq(design, sample["y_next"].to_numpy(), rcond=None)[0]
        alpha = float(coef[0])
        beta = min(float(coef[1]), 0.0)
        gamma = float(coef[2])

        forecast = alpha + beta * z_now + gamma * y_now
        risk_free = math.log(1.0 + irx_now / 100.0 / 12.0)
        return max(forecast - risk_free, 0.0)
