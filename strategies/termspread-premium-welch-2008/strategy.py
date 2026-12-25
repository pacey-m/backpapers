"""Equity premium timing with a term-spread regression.

Paper: Welch, I. and Goyal, A. (2008), "A Comprehensive Look at The Empirical
Performance of Equity Premium Prediction", Review of Financial Studies 21(4),
1455-1508. doi:10.1093/rfs/hhm014

Rules (meta.json "rules"):
1. Decide on the last session of each month. Trade SPY only; ^TNX and ^IRX are
   signals and always have zero weight.
2. Take the close of SPY, ^TNX and ^IRX on the last session of each calendar
   month in the available history, including the decision date.
3. The predictor at month-end m is the term spread
   x(m) = (^TNX(m) - ^IRX(m)) / 100.
4. The equity premium for month m+1 is
   y(m+1) = ln(SPY(m+1) / SPY(m)) - ln(1 + ^IRX(m) / 1200).
5. Form the pairs (x(m), y(m+1)) from consecutive month-ends and keep the most
   recent 32 pairs, or all of them if fewer. With fewer than 24 pairs, hold no
   position.
6. Fit ordinary least squares y(m+1) = a + b * x(m) on these pairs. The forecast
   for next month is f = a + b * x(t), where t is the decision date.
7. The benchmark forecast is the mean of y over the same pairs.
8. If f is above the benchmark mean, hold SPY at +100% of NAV. If f is below it,
   hold SPY at -100% of NAV (short). If they are equal, or x has no variation in
   the window, hold no position.
9. Hold the position until the next month-end decision.

Implementation notes
* A missing yield is forward-filled from the previous session before month-end
  values are taken. Yields are used as quoted (in percent), including values at
  or below zero.
* A month-end is the last row of each calendar month in the window. The decision
  date is always the last row. On the engine's one forced initial decision,
  which is not a month-end, the latest close stands in for the current month-end.
* lookback = 700 sessions covers the 33 month-ends needed for 32 pairs.
* With an intercept, f - mean(y) = b * (x(t) - mean of the lagged x). A
  difference smaller than 1e-12 in absolute value counts as equal, and a range
  of x smaller than 1e-12 counts as no variation.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MAX_PAIRS = 32
MIN_PAIRS = 24
TOLERANCE = 1e-12


class Strategy(BaseStrategy):
    universe = ["SPY", "^TNX", "^IRX"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        filled = prices.ffill()
        month_end = filled.groupby(filled.index.to_period("M")).last()

        spy = month_end["SPY"]
        bill = month_end["^IRX"]
        spread = (month_end["^TNX"] - bill) / 100.0
        premium = np.log(spy / spy.shift(1)) - np.log1p(bill.shift(1) / 1200.0)

        pairs = pd.DataFrame({"x": spread.shift(1), "y": premium}).dropna().tail(MAX_PAIRS)
        x_now = float(spread.iloc[-1])
        if len(pairs) < MIN_PAIRS or not np.isfinite(x_now):
            return {"SPY": 0.0}

        x = pairs["x"].to_numpy(dtype=float)
        y = pairs["y"].to_numpy(dtype=float)
        if float(x.max() - x.min()) < TOLERANCE:
            return {"SPY": 0.0}

        x_dev = x - x.mean()
        slope = float(np.dot(x_dev, y - y.mean()) / np.dot(x_dev, x_dev))
        # Forecast minus the benchmark (historical mean) forecast.
        edge = slope * (x_now - float(x.mean()))

        if edge >= TOLERANCE:
            return {"SPY": 1.0}
        if edge <= -TOLERANCE:
            return {"SPY": -1.0}
        return {"SPY": 0.0}
