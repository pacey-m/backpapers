"""Equity market timing with last month's long Treasury return.

Paper: Welch, I. and Goyal, A. (2008), "A Comprehensive Look at The Empirical
Performance of Equity Premium Prediction", Review of Financial Studies 21(4),
1455-1508. doi:10.1093/rfs/hhm014

Rules (meta.json "rules"):
1. Instruments: SPY is traded. TLT and BIL are used only for the signal and
   always have weight 0.
2. Decide on the last session of each month. For SPY, TLT and BIL, take the
   month-end close (the last adjusted close of each calendar month) from the
   available history, including the current month-end. Use the most recent 33
   month-end closes, or all of them if fewer are available, which gives up to 32
   monthly returns.
3. For each month s, the predictor x(s) is TLT's simple total return:
   close(s) / close(s-1) - 1.
4. For each month s, the equity excess return y(s) is
   ln(SPY close(s) / SPY close(s-1)) - ln(BIL close(s) / BIL close(s-1)).
5. Form all pairs (x(s-1), y(s)) available in the window, ending with the current
   month's y. With the full window this is 31 pairs. If there are fewer than 24
   pairs, hold no position.
6. Estimate y(s) = a + b * x(s-1) by ordinary least squares on these pairs.
7. Forecast next month's excess return as a + b * x(current month).
8. The benchmark forecast is the simple mean of the y values in the same pairs.
9. If the forecast is above the benchmark mean, set SPY to +100% of NAV. If it is
   below, set SPY to -100%. If they are exactly equal, or the predictor has zero
   variance, set SPY to 0.
10. Hold the position until the next month-end. The rule is always long or short
    apart from those edge cases, so it is expected to be short roughly half of
    the time.

Implementation notes
* Month-end closes are the last non-missing close of each calendar month in the
  window. A month where any of the three prices is missing is dropped before
  returns are computed.
* The engine's one forced initial decision, two sessions before OOS_START, is
  not a month-end; there the latest close stands in for the current month-end.
* lookback = 700 sessions (about 33 months) is enough to contain the 33 most
  recent month-end closes.
* "Zero variance" means every predictor value in the regression pairs is the
  same.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MONTH_ENDS = 33
MIN_PAIRS = 24
POSITION = 1.0


class Strategy(BaseStrategy):
    universe = ["SPY", "TLT", "BIL"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        month_end = month_end[self.universe].dropna().iloc[-MONTH_ENDS:]

        x = month_end["TLT"] / month_end["TLT"].shift(1) - 1.0
        y = np.log(month_end["SPY"]).diff() - np.log(month_end["BIL"]).diff()
        pairs = pd.DataFrame({"x_prev": x.shift(1), "y": y}).dropna()

        spy = 0.0
        if len(pairs) >= MIN_PAIRS:
            spy = self._position(
                pairs["x_prev"].to_numpy(),
                pairs["y"].to_numpy(),
                float(x.iloc[-1]),
            )
        return {"SPY": spy, "TLT": 0.0, "BIL": 0.0}

    def _position(self, x_prev: np.ndarray, y: np.ndarray, x_now: float) -> float:
        if np.ptp(x_prev) == 0.0:
            return 0.0
        x_dev = x_prev - x_prev.mean()
        benchmark = float(y.mean())
        slope = float((x_dev * (y - benchmark)).sum() / (x_dev ** 2).sum())
        intercept = benchmark - slope * float(x_prev.mean())
        forecast = intercept + slope * x_now
        if forecast > benchmark:
            return POSITION
        if forecast < benchmark:
            return -POSITION
        return 0.0
