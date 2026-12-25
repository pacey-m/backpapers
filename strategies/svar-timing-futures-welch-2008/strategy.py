"""Variance-regression timing across eight futures markets.

Paper: Welch, I. and Goyal, A. (2008), "A Comprehensive Look at The Empirical
Performance of Equity Premium Prediction", Review of Financial Studies.
doi:10.1093/rfs/hhm014

Rules (meta.json "rules"):
1. Markets: ES=F, ZN=F, CL=F, GC=F, ZC=F, LE=F, 6E=F and 6J=F. Each is modelled
   on its own, using only its own prices. Decisions are made on the last session
   of each month.
2. For each market, take the daily closes available up to the decision date
   (missing values dropped) and compute simple daily returns.
3. For each calendar month in the window, the realised variance is the sum of
   the squared daily returns dated in that month (no demeaning). The monthly
   return is the natural log of that month's last close divided by the previous
   month's last close.
4. The earliest calendar month in the price window is dropped because it may be
   incomplete and has no previous month-end. The month ending on the decision
   date counts as complete.
5. Build pairs of (realised variance of month s, return of month s+1) from all
   consecutive usable months, ending with the return of the month that has just
   finished. Fit ordinary least squares with an intercept: next-month return =
   a + b x variance.
6. Forecast next month's return as a + b times the realised variance of the
   month just finished.
7. The benchmark is the historical mean: the simple average of the monthly
   returns used as the dependent variable in that same regression.
8. If the forecast is above the historical mean, hold a long position of +1/8 of
   NAV in notional in that market. If it is below, hold -1/8. If the two are
   equal, hold 0.
9. If a market has fewer than 24 regression pairs, or its regression cannot be
   computed (for example, the variance has no variation or the data are not
   finite), its weight is 0.
10. Each market's slice stays at 1/8 even when other markets are at 0, so gross
    exposure is at most 1. There is no volatility scaling, no sign restriction on
    the slope and no truncation of forecasts. Positions are held until the next
    month-end.

Implementation notes
* lookback = 700 sessions (about 33 calendar months), which gives about 32
  regression pairs.
* "Consecutive usable months" are consecutive months of the market's own price
  series after missing values are dropped.
* The engine's forced initial decision is not a month-end; the latest, partial
  month is then treated like any other finished month.
* A non-positive month-end price ratio (no logarithm) counts as non-finite data.
* All eight weights are returned at every decision.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKETS = ["ES=F", "ZN=F", "CL=F", "GC=F", "ZC=F", "LE=F", "6E=F", "6J=F"]
SLICE = 1.0 / 8.0
MIN_PAIRS = 24


class Strategy(BaseStrategy):
    universe = ["ES=F", "ZN=F", "CL=F", "GC=F", "ZC=F", "LE=F", "6E=F", "6J=F"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        return {t: self._signal(prices[t].dropna()) for t in MARKETS}

    def _signal(self, close: pd.Series) -> float:
        """Target weight of one market from its own daily closes."""
        months = close.index.to_period("M")
        daily = close / close.shift(1) - 1.0
        # A missing return must not be skipped silently by the monthly sum. The
        # first row is always missing, but its month is dropped below.
        squared = (daily ** 2).where(daily.notna(), np.inf)
        variance = squared.groupby(months).sum()

        month_close = close.groupby(months).last()
        ratio = month_close / month_close.shift(1)
        monthly_return = np.log(ratio.where(ratio > 0.0))

        # Drop the earliest month; its last close is still the base of the next.
        v = variance.iloc[1:].to_numpy(dtype=float)
        r = monthly_return.iloc[1:].to_numpy(dtype=float)
        if len(v) - 1 < MIN_PAIRS:
            return 0.0

        x = v[:-1]  # variance of month s
        y = r[1:]   # return of month s+1
        latest = float(v[-1])
        if not (np.isfinite(x).all() and np.isfinite(y).all() and np.isfinite(latest)):
            return 0.0
        if np.ptp(x) <= 0.0:
            return 0.0

        x_mean = float(x.mean())
        y_mean = float(y.mean())
        dx = x - x_mean
        sxx = float((dx ** 2).sum())
        if sxx <= 0.0:
            return 0.0
        slope = float((dx * (y - y_mean)).sum()) / sxx
        intercept = y_mean - slope * x_mean
        forecast = intercept + slope * latest

        if not np.isfinite(forecast):
            return 0.0
        if forecast > y_mean:
            return SLICE
        if forecast < y_mean:
            return -SLICE
        return 0.0
