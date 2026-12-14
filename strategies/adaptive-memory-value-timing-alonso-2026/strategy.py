"""Adaptive-memory value factor timing (IWD minus IWF).

Paper: Noguer Alonso, M. (2026), "When Does a Changepoint Filter Improve Factor
Forecasts?", Zenodo. doi:10.5281/zenodo.24958420

Rules (meta.json "rules"):
1. Universe: IWD (value) and IWF (growth). The monthly factor return is
   r_t = (IWD month return) - (IWF month return), using month-end adjusted closes.
2. At each month-end, compute the forecast mean m as an exponentially weighted
   average of the last 60 monthly factor returns (the current month's return
   included), with weights proportional to 0.5^(age/12), where age is 0 for the
   latest month and the half-life is 12 months. Require at least 36 months of
   history, otherwise hold cash.
3. If m > 0, set weights IWD = +0.5 and IWF = -0.5. If m < 0, set IWD = -0.5 and
   IWF = +0.5. If m == 0, hold cash. Gross exposure is 1.
4. Rebalance at each month-end and hold until the next month-end. Trades execute
   at the next session's close as per the engine.

Implementation notes
* Month-end closes are the last close of each calendar month in the window. The
  decision date's close is the last row, so it is the "current month-end" and
  the current month's return is included. (The engine's forced first decision is
  not a month-end; there the latest close stands in for it.) The first month in
  the window is usually partial, but its last close is still that month's
  month-end close, so every monthly return in the series is a full month.
* "Weights proportional to" is read as normalised weights summing to 1. Only the
  sign of m is used, so normalisation does not change the position.
* Data limit (deviation): warm-up data starts 2015-01-02, so lookback is capped
  at 700 sessions (about 33 monthly returns). The 60-month window and the
  36-month minimum cannot be met; as the extraction step directs, the average
  uses all available monthly returns (up to 60) and the minimum is relaxed to
  24 months. Months older than ~33 would carry at most ~15% of the latest
  month's weight, so the truncation changes m only slightly.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW_MONTHS = 60
MIN_MONTHS = 24  # relaxed from 36: the data window holds only ~33 monthly returns
HALF_LIFE = 12.0
LEG = 0.5


class Strategy(BaseStrategy):
    universe = ["IWD", "IWF"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        monthly = month_end.pct_change()
        factor = (monthly["IWD"] - monthly["IWF"]).dropna().iloc[-WINDOW_MONTHS:]
        if len(factor) < MIN_MONTHS:
            return {"IWD": 0.0, "IWF": 0.0}

        ages = np.arange(len(factor) - 1, -1, -1, dtype=float)  # 0 = latest month
        w = 0.5 ** (ages / HALF_LIFE)
        w = w / w.sum()
        m = float(np.dot(w, factor.to_numpy(dtype=float)))

        if not np.isfinite(m) or m == 0.0:
            return {"IWD": 0.0, "IWF": 0.0}
        if m > 0.0:
            return {"IWD": LEG, "IWF": -LEG}
        return {"IWD": -LEG, "IWF": LEG}
