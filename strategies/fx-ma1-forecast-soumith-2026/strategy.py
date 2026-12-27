"""Daily MA(1) forecast trading in currencies.

Paper: Soumith, D. and Sravani, M. (2026), "Forecasting USD-INR Exchange Rate
Volatility: A Comparative Study of ARIMA, EGARCH and ARIMA-EGARCH-ANN Hybrid
Model", International Journal of Economic Perspectives 20(12), 170-179.
https://ijeponline.com/index.php/journal/article/view/1216

Rules (meta.json "rules"):
1. Universe: EUR_USD, GBP_USD, AUD_USD, NZD_USD, USD_JPY, USD_CHF, USD_CAD,
   USD_NOK and USD_SEK. Decide every session (daily).
2. For each pair, take the last 650 daily log returns of the pair as quoted,
   r_t = ln(P_t / P_t-1), ending on the decision date. This needs 651 closes.
3. Set the constant mu to the mean of those 650 returns.
4. Fit r_t = mu + e_t + theta * e_t-1 by conditional least squares. For each
   theta on the grid from -0.95 to 0.95 in steps of 0.005, compute
   e_t = (r_t - mu) - theta * e_t-1 over the window in time order, starting
   from a previous error of 0. Keep the theta with the smallest sum of squared
   errors.
5. The forecast for the next session is mu + theta * e_T, where e_T is the last
   error in the window under the chosen theta.
6. Weight each pair +1/9 (long the pair) if its forecast is positive, -1/9
   (short) if negative, and 0 if exactly zero. Gross exposure is therefore at
   most 1.
7. A pair with fewer than 651 valid closes gets weight 0; the other pairs keep
   their 1/9 weights.
8. Positions are re-set each session from the new forecasts. The model is
   re-estimated on every decision date.

Implementation notes
* A valid close is a non-missing, positive price. Each pair uses its own last
  651 valid closes. lookback is slightly above 651 to leave room for any gaps.
* The error recursion runs once over time, vectorised across the whole theta
  grid and all pairs. The grid is built from integers so that it is exact.
* Ties in the sum of squared errors go to the first theta in ascending order.
* Weights refer to the pair as quoted: a positive weight on USD_xxx is long
  dollars.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

N_RETURNS = 650
N_CLOSES = N_RETURNS + 1
THETA_GRID = np.arange(-190, 191) / 200
SLICE = 1.0 / 9.0


class Strategy(BaseStrategy):
    universe = [
        "EUR_USD",
        "GBP_USD",
        "AUD_USD",
        "NZD_USD",
        "USD_JPY",
        "USD_CHF",
        "USD_CAD",
        "USD_NOK",
        "USD_SEK",
    ]
    rebalance = "D"
    lookback = 660

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {pair: 0.0 for pair in self.universe}

        pairs: list[str] = []
        columns: list[np.ndarray] = []
        for pair in self.universe:
            closes = prices[pair]
            closes = closes[closes > 0]
            if len(closes) < N_CLOSES:
                continue
            values = closes.iloc[-N_CLOSES:].to_numpy(dtype=float)
            pairs.append(pair)
            columns.append(np.diff(np.log(values)))

        if not pairs:
            return target

        returns = np.column_stack(columns)          # (time, pair)
        mu = returns.mean(axis=0)
        demeaned = returns - mu

        theta = THETA_GRID[:, None]                 # (theta, 1)
        error = np.zeros((len(THETA_GRID), len(pairs)))
        sse = np.zeros_like(error)
        for row in demeaned:
            error = row - theta * error
            sse += error * error

        best = np.argmin(sse, axis=0)               # first minimum = lowest theta
        last_error = error[best, np.arange(len(pairs))]
        forecast = mu + THETA_GRID[best] * last_error

        for pair, value in zip(pairs, forecast):
            if value > 0:
                target[pair] = SLICE
            elif value < 0:
                target[pair] = -SLICE
        return target
