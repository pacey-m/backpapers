"""Trend-component return forecast timing of the S&P 500 (EEMD proxy).

Paper: Dai, Z. and Zhu, H. (2019), "Forecasting stock market returns by
combining sum-of-the-parts and ensemble empirical mode decomposition",
Applied Economics. doi:10.1080/00036846.2019.1688244

Rules (meta.json "rules"):
1. Decide at each month-end using SPY adjusted closes; trades execute at the
   next session's close (engine default).
2. Take the last 18 month-end log closes of SPY. Compute the smoothed
   component S_k as the 12-month trailing simple average of month-end log
   closes, for the current month-end t and for t-6.
3. Forecast of next month's log return: f = (S_t - S_{t-6}) / 6, the average
   monthly change of the smoothed component over the last 6 months.
4. Estimate the monthly return variance v as the sample variance of
   non-overlapping month-end log returns over the last 24 months. If fewer
   than 24 are available, use all of them (at least 12).
5. Target weight in SPY = clip(f / (3 * v), 0, 1.5), i.e. risk aversion 3,
   long only, up to 150% leverage. The rest is cash earning nothing.
6. No short positions.

Implementation notes
* Month-end closes are the last close of each calendar month in the window.
  The decision date's close is the last row, so it is the current month-end
  close (at the engine's forced first decision, which is not a month-end, the
  latest close stands in for it).
* S_t averages month-ends t-11..t; S_{t-6} averages month-ends t-17..t-6.
* Variance uses ddof=1 on the last up-to-24 month-end log returns.
* Not enough history (fewer than 18 month-ends or fewer than 12 returns), a
  non-finite forecast, or v <= 0: hold 0.
* lookback = 700 sessions gives about 33 month-ends (25 needed for 24 returns).
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SMOOTH_MONTHS = 12
SLOPE_MONTHS = 6
VAR_MONTHS = 24
MIN_VAR_MONTHS = 12
RISK_AVERSION = 3.0
MAX_WEIGHT = 1.5


class Strategy(BaseStrategy):
    universe = ["SPY"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        px = prices["SPY"].dropna()
        px = px[px > 0]
        if px.empty:
            return {"SPY": 0.0}
        month_end = px.groupby(px.index.to_period("M")).last()
        log_me = np.log(month_end.astype(float))

        needed = SMOOTH_MONTHS + SLOPE_MONTHS  # 18 month-ends
        if len(log_me) < needed:
            return {"SPY": 0.0}
        s_t = float(log_me.iloc[-SMOOTH_MONTHS:].mean())
        s_lag = float(log_me.iloc[-needed:-SLOPE_MONTHS].mean())
        f = (s_t - s_lag) / SLOPE_MONTHS

        rets = log_me.diff().dropna().iloc[-VAR_MONTHS:]
        if len(rets) < MIN_VAR_MONTHS:
            return {"SPY": 0.0}
        v = float(rets.var(ddof=1))

        if not (math.isfinite(f) and math.isfinite(v)) or v <= 0.0:
            return {"SPY": 0.0}
        w = min(max(f / (RISK_AVERSION * v), 0.0), MAX_WEIGHT)
        return {"SPY": float(w)}
