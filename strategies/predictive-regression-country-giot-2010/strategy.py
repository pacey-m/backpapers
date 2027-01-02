"""Stock market timing with a relative T-bill yield predictive regression.

Paper: Giot, P. and Petitjean, M. J. K. (2011), "On the statistical and economic
performance of stock return predictive regression models: an international
perspective", Quantitative Finance. doi:10.1080/14697680903468971

Rules (meta.json "rules"):
1. Decide on the last session of each month R, using only data up to that date,
   and trade at the next session's close. The portfolio is either 100% SPY or
   100% BIL, never short and never leveraged. ^IRX is a signal only (weight 0).
2. For each month t, take the last available SPY adjusted close of the month and
   compute the monthly total log return y_t = ln(P_t / P_{t-1}). Returns are
   nominal.
3. Let b_t be the last ^IRX value of month t (annual yield in percent). The
   predictor is z_t = b_t minus the average of the 12 month-end values b_{t-11}
   to b_t (the current month is included: our choice).
4. At month-end R, estimate by OLS y_{t+1} = alpha + beta * z_t + gamma * y_t
   over every month t from the first one with both z_t and y_t through R-1. The
   window is recursive (expanding). Make no decision until 100 month-end closes
   are available (counting them from the start of the data is our choice).
5. The expected sign of beta is negative. If the estimated beta is positive, set
   it to zero for the forecast and keep the estimated alpha and gamma unchanged
   (applying this restriction to the trading forecast is our reading).
6. Forecast the next month's stock return as alpha + beta * z_R + gamma * y_R,
   and compare it with the one-month T-bill return known at R, b_R / 1200.
7. If the forecast is strictly above b_R / 1200, hold 100% SPY; otherwise hold
   100% BIL (a tie goes to BIL: our choice). The paper does not report how often
   the rule is out of stocks.

Implementation notes
* expanding = True: the regression uses every month since the data begins.
  lookback = 2095 sessions is what the first decision needs: January 2015 to
  April 2023 holds 100 month-end closes.
* A missing ^IRX value is forward-filled before taking month-end values.
* If a decision date is not a month-end (the engine's forced initial decision),
  the unfinished month is dropped, so only true month-end values are used.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

AVERAGE_MONTHS = 12
MIN_MONTHS = 100


class Strategy(BaseStrategy):
    universe = ["SPY", "BIL", "^IRX"]
    rebalance = "M"
    lookback = 2095
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        month_end = prices.ffill().groupby(prices.index.to_period("M")).last()
        if not ctx.is_month_end:
            month_end = month_end.iloc[:-1]
        if len(month_end) < MIN_MONTHS:
            return None

        spy = month_end["SPY"]
        bill = month_end["^IRX"]
        y = np.log(spy / spy.shift(1)).to_numpy(dtype=float)
        z = (bill - bill.rolling(AVERAGE_MONTHS).mean()).to_numpy(dtype=float)

        # Pairs (z_t, y_t) -> y_{t+1} for t up to R-1.
        x_z, x_y, target = z[:-1], y[:-1], y[1:]
        valid = np.isfinite(x_z) & np.isfinite(x_y) & np.isfinite(target)
        design = np.column_stack([np.ones(int(valid.sum())), x_z[valid], x_y[valid]])
        alpha, beta, gamma = np.linalg.lstsq(design, target[valid], rcond=None)[0]
        beta = min(beta, 0.0)

        forecast = float(alpha + beta * z[-1] + gamma * y[-1])
        threshold = float(bill.iloc[-1]) / 1200.0
        if not (np.isfinite(forecast) and np.isfinite(threshold)):
            return None
        if forecast > threshold:
            return {"SPY": 1.0, "BIL": 0.0}
        return {"SPY": 0.0, "BIL": 1.0}
