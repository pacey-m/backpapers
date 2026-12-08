"""Equity market timing with the Dow's distance to its 52-week high.

Paper: Lyu, J. and Tu, Y. (2026), "Return predictability subject to predictor
bounds", Econometric Reviews. doi:10.1080/07474938.2026.2754391

Rules (meta.json "rules"):
1. Define the nearness signal on each session t as x_t = ^DJI close on t divided
   by the maximum ^DJI close over the 252 sessions ending at t (t included).
   x_t lies between 0 and 1.
2. On the last session of each month, build an estimation sample from the
   available history window (up to about 700 sessions). Include every session t
   that has 251 prior sessions (so x_t is defined) and at least 21 later
   sessions up to and including today.
3. For each such t, compute the dependent variable y_t = SPY close at t+21
   sessions divided by SPY close at t, minus 1. Overlapping daily observations
   are used.
4. Run an ordinary least squares regression of y_t on a constant and x_t:
   y = a + b*x.
5. Compute the forecast f = a + b*x_today, using today's nearness value.
6. If f > 0, hold 100% of NAV in SPY. Otherwise hold 0% (all cash, earning
   nothing). ^DJI always has weight 0.
7. If fewer than 250 regression observations are available, hold 100% SPY.
8. Rebalance at each month-end. Positions are held until the next month-end
   decision.

Implementation notes
* lookback = 700 sessions. SPY and ^DJI are aligned on common sessions by
  dropping any row with a NaN before anything is computed.
* Estimation sample: row positions i with i >= 251 and i + 21 <= last row.
  x_i = DJI[i] / max(DJI[i-251..i]); y_i = SPY[i+21] / SPY[i] - 1.
  With 700 rows this gives 428 observations.
* OLS via numpy.linalg.lstsq with a constant column. If x has zero variance,
  the fit fails, today's x is undefined, or the forecast is not finite, the
  strategy holds 100% SPY (the simplest reading of the fallback in rule 7).
* The engine's one forced initial decision (not a month-end) applies the same
  rule to the latest close.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

HIGH_WINDOW = 252
HORIZON = 21
MIN_OBS = 250
TRADED = "SPY"
SIGNAL = "^DJI"


class Strategy(BaseStrategy):
    universe = ["SPY", "^DJI"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        invested = {TRADED: 1.0, SIGNAL: 0.0}
        data = prices[[TRADED, SIGNAL]].dropna()
        n = len(data)
        if n < HIGH_WINDOW:
            return invested

        spy = data[TRADED].to_numpy(dtype=float)
        dji = data[SIGNAL].to_numpy(dtype=float)
        x = (data[SIGNAL] / data[SIGNAL].rolling(HIGH_WINDOW).max()).to_numpy(dtype=float)

        last = n - 1
        start = HIGH_WINDOW - 1
        end = last - HORIZON  # inclusive
        if end - start + 1 < MIN_OBS:
            return invested

        idx = np.arange(start, end + 1)
        xs = x[idx]
        ys = spy[idx + HORIZON] / spy[idx] - 1.0
        ok = np.isfinite(xs) & np.isfinite(ys)
        xs, ys = xs[ok], ys[ok]
        x_today = x[last]
        if len(xs) < MIN_OBS or not np.isfinite(x_today) or float(np.var(xs)) <= 0.0:
            return invested

        design = np.column_stack([np.ones(len(xs)), xs])
        try:
            coef = np.linalg.lstsq(design, ys, rcond=None)[0]
        except np.linalg.LinAlgError:
            return invested
        forecast = float(coef[0] + coef[1] * x_today)
        if not np.isfinite(forecast):
            return invested
        return {TRADED: 1.0 if forecast > 0.0 else 0.0, SIGNAL: 0.0}
