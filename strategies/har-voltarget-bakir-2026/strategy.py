"""HAR volatility targeting on Turkish equities (TUR).

Paper: BAKIR, M. R. (2026), "The Predictive Redundancy of Volatility
Connectedness: A Forecasting Audit of Borsa Istanbul Sector Indices",
International Review of Economics & Finance. doi:10.1016/j.iref.2026.106306

Rules (meta.json "rules"):
1. Instrument: TUR only. Decide on the last session of each week, using adjusted
   closes up to and including that day.
2. Compute daily log returns r_t of TUR and use the daily variance proxy
   v_t = r_t squared.
3. For each session t define three predictors: D_t = v_t, W_t = the mean of v
   over the last 5 sessions (t-4 to t), and M_t = the mean of v over the last 22
   sessions (t-21 to t). The target Y_t = the mean of v over the next 5 sessions
   (t+1 to t+5).
4. On each decision date, fit by ordinary least squares
   Y_t = a + b_D*D_t + b_W*W_t + b_M*M_t on the most recent 500 sessions t whose
   target is fully known (t+5 is no later than the decision date). If fewer than
   500 are available, use all of them, provided there are at least 250;
   otherwise hold no position.
5. Forecast next week's daily variance F by applying the fitted coefficients to
   D, W and M at the decision date.
6. Let V be the mean of v over the sessions used as t in the regression (the
   long-run variance level). Floor F at 0.25 times V.
7. Set the TUR weight to the square root of V / F, capped at 1.5. The position is
   always long. Any weight above 1 is borrowed and any weight below 1 leaves the
   remainder in cash.
8. Hold the weight until the next weekly decision. The strategy is expected to be
   invested all the time, with only the size of the position changing.

Implementation notes
* Missing closes are dropped before returns are computed.
* The window holds only data up to the decision date, so a target Y_t is defined
  only when t+5 is no later than that date.
* 500 regression rows need 500 + 21 (for M) + 5 (for Y) returns, which is 527
  prices. lookback = 530 leaves a small margin.
* If V is zero or not finite, or the forecast is not finite, the weight is zero.
* The engine's forced initial decision may not fall on a week-end; the same
  calculation is applied there.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "TUR"
WEEK = 5
MONTH = 22
HORIZON = 5
FIT_WINDOW = 500
MIN_FIT = 250
FLOOR_FRACTION = 0.25
MAX_WEIGHT = 1.5
PREDICTORS = ["D", "W", "M"]


class Strategy(BaseStrategy):
    universe = ["TUR"]
    rebalance = "W"
    lookback = 530

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices[TICKER].dropna()
        v = np.log(close / close.shift(1)).dropna() ** 2

        data = pd.DataFrame(
            {
                "D": v,
                "W": v.rolling(WEEK).mean(),
                "M": v.rolling(MONTH).mean(),
                # Mean of v over t+1 to t+5.
                "Y": v.rolling(HORIZON).mean().shift(-HORIZON),
            }
        )
        sample = data.dropna().iloc[-FIT_WINDOW:]
        if len(sample) < MIN_FIT:
            return {TICKER: 0.0}

        long_run = float(sample["D"].mean())
        if not math.isfinite(long_run) or long_run <= 0.0:
            return {TICKER: 0.0}

        design = np.column_stack([np.ones(len(sample)), sample[PREDICTORS].to_numpy()])
        coef = np.linalg.lstsq(design, sample["Y"].to_numpy(), rcond=None)[0]

        latest = data[PREDICTORS].iloc[-1].to_numpy()
        forecast = float(coef[0] + np.dot(coef[1:], latest))
        if not math.isfinite(forecast):
            return {TICKER: 0.0}
        forecast = max(forecast, FLOOR_FRACTION * long_run)

        return {TICKER: float(min(math.sqrt(long_run / forecast), MAX_WEIGHT))}
