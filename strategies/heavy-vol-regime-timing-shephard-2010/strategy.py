"""HEAVY-style volatility forecast regime timing on SPY.

Paper: Shephard, N. and Sheppard, K. (2010), "Realising the future: forecasting
with high-frequency-based volatility (HEAVY) models", Journal of Applied
Econometrics. doi:10.1002/jae.1158

Rules (meta.json "rules"):
1. Each session t, compute the daily close-to-close log return r_t of SPY.
2. Maintain a variance forecast recursively:
   h_{t+1} = (1 - a - b) * L + a * r_t^2 + b * h_t, with a = 0.10 and b = 0.85.
3. L is the long-run variance, taken as the mean of r^2 over the available
   history window (up to about 700 sessions).
4. Initialise h at L at the start of the window and run the recursion over the
   whole available history window.
5. Compute the median of the forecast series h over the last 252 sessions,
   including today's forecast.
6. If today's forecast h_{t+1} is below or equal to that median, target weight
   is +1.0 in SPY. Otherwise the target weight is 0 (cash, no interest).
7. Rebalance daily. Expected to be in cash about half of the time.
8. Trades execute at the next session's close.

Implementation notes
* lookback = 700 sessions; log returns are taken over the window passed in
  (NaN returns are dropped). L is the mean squared log return of that window.
* The forecast series is the h produced after each return (one per session);
  the initial value h = L is the starting state and is not counted among the
  252 forecasts. The last value is today's forecast h_{t+1}.
* If fewer than 252 forecasts exist, or the forecast is not finite, hold cash
  (per the extraction notes).
* The weight is re-sent every session; with a single fully invested asset the
  holding does not drift away from 1.0, so this causes no extra trading.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

ALPHA = 0.10
BETA = 0.85
MEDIAN_WINDOW = 252


class Strategy(BaseStrategy):
    universe = ["SPY"]
    rebalance = "D"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices["SPY"].astype(float)
        r = np.log(close).diff().dropna()
        r = r[np.isfinite(r.to_numpy())]
        if len(r) < MEDIAN_WINDOW:
            return {"SPY": 0.0}

        r2 = (r ** 2).to_numpy()
        long_run = float(r2.mean())
        h = long_run
        forecasts = np.empty(len(r2))
        for i, x in enumerate(r2):
            h = (1.0 - ALPHA - BETA) * long_run + ALPHA * float(x) + BETA * h
            forecasts[i] = h

        today = float(forecasts[-1])
        median = float(np.median(forecasts[-MEDIAN_WINDOW:]))
        if not (math.isfinite(today) and math.isfinite(median)):
            return {"SPY": 0.0}
        return {"SPY": 1.0 if today <= median else 0.0}
