"""Stock market timing with a term-spread predictive regression.

Paper: Giot, P. and Petitjean, M. J. K. (2011), "On the statistical and economic
performance of stock return predictive regression models: an international
perspective", Quantitative Finance. doi:10.1080/14697680903468971

Rules (meta.json "rules"):
1. Data are monthly: on the last NYSE session of each month take the adjusted
   closes of SPY and BIL and the closing values of ^IRX (13-week T-bill yield,
   percent) and ^TNX (10-year Treasury yield, percent), using the last available
   value on or before that day.
2. The monthly excess stock return y_t is ln(SPY_t / SPY_{t-1}) minus
   ln(BIL_t / BIL_{t-1}), measured from month-end to month-end.
3. The predictor is the negative term spread z_t = -(ln(^TNX_t) - ln(S_t)),
   where S_t = max(^IRX_t, 0.01) in percent; the 0.01% floor, needed because
   bill yields were at or below zero in some months, is our choice.
4. At each month-end R, estimate by OLS the regression
   y_{t+1} = alpha + beta * z_t + gamma * y_t on all monthly pairs whose y_{t+1}
   is known by R (expanding window from the start of the data in 2015). No
   position is taken until at least 100 monthly excess returns are available
   (first decision around May 2023).
5. The expected sign of beta on the negated spread is negative. If the estimated
   beta is positive, set it to zero, leaving alpha and gamma as estimated. The
   forecast for next month is alpha + beta * z_R + gamma * y_R. No small-sample
   (Stambaugh or Lewellen) correction is applied.
6. If the forecast excess return is greater than zero, put 100% of NAV in SPY
   and 0% in BIL; otherwise (including a forecast of exactly zero, our choice)
   put 100% in BIL and 0% in SPY. The yield indices always have zero weight.
   There is no short position or leverage; the paper does not state how often the
   rule is out of stocks.
7. Repeat at every month-end with one more month of data, holding the chosen
   position for one month. Trades execute at the next session's close.

Implementation notes
* The class is expanding: ``prices`` holds every session since the data begin.
  lookback = 2117 sessions is January 2015 to the end of May 2023, the first
  month-end with 100 monthly excess returns.
* Daily values are forward-filled, then the last row of each calendar month is
  the month-end observation.
* Only completed month-ends are used. If the decision date is not a month-end
  (the engine's forced initial decision), the unfinished month is dropped, so the
  position is the one the latest month-end gives.
* 100 returns give 99 regression pairs. Before that, all weights are zero.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

STOCKS = "SPY"
BILLS = "BIL"
SHORT_YIELD = "^IRX"
LONG_YIELD = "^TNX"
YIELD_FLOOR = 0.01  # percent
MIN_RETURNS = 100


class Strategy(BaseStrategy):
    universe = ["SPY", "BIL", "^IRX", "^TNX"]
    rebalance = "M"
    lookback = 2117
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}

        monthly = prices.ffill().groupby(prices.index.to_period("M")).last()
        if not ctx.is_month_end:
            monthly = monthly.iloc[:-1]
        if len(monthly) - 1 < MIN_RETURNS:
            return flat

        stocks = monthly[STOCKS].to_numpy(dtype=float)
        bills = monthly[BILLS].to_numpy(dtype=float)
        short_yield = np.maximum(monthly[SHORT_YIELD].to_numpy(dtype=float), YIELD_FLOOR)
        long_yield = monthly[LONG_YIELD].to_numpy(dtype=float)

        # y[i] and z[i] both belong to month-end i + 1 (the first month has no return).
        y = np.diff(np.log(stocks)) - np.diff(np.log(bills))
        z = -(np.log(long_yield[1:]) - np.log(short_yield[1:]))

        design = np.column_stack([np.ones(len(y) - 1), z[:-1], y[:-1]])
        coef = np.linalg.lstsq(design, y[1:], rcond=None)[0]
        alpha, beta, gamma = float(coef[0]), float(coef[1]), float(coef[2])
        beta = min(beta, 0.0)

        forecast = alpha + beta * float(z[-1]) + gamma * float(y[-1])
        if not np.isfinite(forecast):
            return flat
        held = STOCKS if forecast > 0.0 else BILLS
        return {**flat, held: 1.0}
