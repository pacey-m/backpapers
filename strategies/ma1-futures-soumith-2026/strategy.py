"""Daily MA(1) return forecast on cross-asset futures.

Paper: Soumith, D. and Sravani, M. (2026), "Forecasting USD-INR Exchange Rate
Volatility: A Comparative Study of ARIMA, EGARCH and ARIMA-EGARCH-ANN Hybrid
Model", International Journal of Economic Perspectives 20(12), 170-179.
https://ijeponline.com/index.php/journal/article/view/1216

Rules (meta.json "rules"):
1. Trade 12 futures: ES=F, NQ=F, ZN=F, ZB=F, CL=F, NG=F, GC=F, HG=F, ZC=F,
   ZS=F, LE=F, HE=F. Decide every session (daily rebalancing).
2. For each future, compute daily log returns r_t = ln(P_t / P_t-1) from
   adjusted closes up to and including the decision date, skipping any return
   where either price is missing or not positive.
3. Take the most recent 500 valid returns as the estimation window. If fewer
   than 250 are available, give that future a weight of 0.
4. Fit the model r_t = mu + e_t + theta * e_t-1 on the window. Set mu to the
   window's mean return and y_t = r_t - mu.
5. For each candidate theta on a grid from -0.95 to 0.95 in steps of 0.005, run
   the recursion e_t = y_t - theta * e_t-1 through the window in time order,
   starting with a previous residual of 0. Choose the theta with the smallest
   sum of squared residuals.
6. The next-day forecast is mu + theta * e_T, where e_T is the last residual in
   the window under the chosen theta. The model is re-estimated at every
   decision.
7. If the forecast is positive, set the future's weight to +1/12. If it is
   negative, set it to -1/12. If it is exactly zero, set it to 0.
8. Weights are notional exposure, so gross exposure is at most 100% of NAV.
   Slices of futures with no signal are not redistributed.

Implementation notes
* P_t-1 is the price on the previous session (row). A missing or non-positive
  price therefore removes both returns that use it; no return spans a gap. If
  the decision date's own return is invalid, e_T is the residual of the latest
  valid return.
* lookback = 560 sessions leaves room for skipped returns, so that 500 valid
  ones are normally available.
* All futures and all grid values are run through one recursion. A window
  shorter than 500 is padded with leading zeros of y, which keeps the residual
  and the sum of squares at 0 until the data starts, so the fit is unchanged.
* On ties in the sum of squares the first (lowest) theta is taken.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 500
MIN_RETURNS = 250
THETAS = np.arange(-190, 191) * 0.005
SLICE = 1.0 / 12.0


class Strategy(BaseStrategy):
    universe = [
        "ES=F", "NQ=F", "ZN=F", "ZB=F", "CL=F", "NG=F",
        "GC=F", "HG=F", "ZC=F", "ZS=F", "LE=F", "HE=F",
    ]
    rebalance = "D"
    lookback = 560

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        closes = prices[self.universe]
        positive = closes.where(closes > 0)
        log_returns = np.log(positive / positive.shift(1))

        count = len(self.universe)
        demeaned = np.zeros((WINDOW, count))
        mu = np.zeros(count)
        enough = np.zeros(count, dtype=bool)
        for j, ticker in enumerate(self.universe):
            returns = log_returns[ticker].to_numpy(dtype=float)
            returns = returns[np.isfinite(returns)][-WINDOW:]
            if returns.size < MIN_RETURNS:
                continue
            enough[j] = True
            mu[j] = returns.mean()
            demeaned[WINDOW - returns.size:, j] = returns - mu[j]

        # residual and sse have one row per theta and one column per future.
        theta = THETAS[:, None]
        residual = np.zeros((THETAS.size, count))
        sse = np.zeros((THETAS.size, count))
        for y in demeaned:
            residual = y - theta * residual
            sse += residual ** 2

        best = sse.argmin(axis=0)
        forecast = mu + THETAS[best] * residual[best, np.arange(count)]

        return {
            ticker: float(np.sign(forecast[j]) * SLICE) if enough[j] else 0.0
            for j, ticker in enumerate(self.universe)
        }
