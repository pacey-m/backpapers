"""Variance risk premium forecasts for gold and crude oil.

Paper: Li, J. and Zinna, G. (2017), "The Variance Risk Premium: Components,
Term Structures, and Stock Return Predictability", Journal of Business and
Economic Statistics. doi:10.1080/07350015.2016.1191502

Rules (meta.json "rules"):
1. Trade two assets separately, GLD with the volatility index ^GVZ and USO with
   ^OVX. ^GVZ, ^OVX and ^IRX are signals only and always have zero weight.
2. At each month-end, compute each asset's model-free variance risk premium as
   realised variance minus implied variance. Realised variance is 252/21 times
   the sum of the squared daily log returns of the ETF over the last 21
   sessions. Implied variance is the month-end close of its volatility index
   divided by 100, then squared.
3. The variable to forecast is the ETF's excess return over the following month:
   the month-end to month-end simple return minus the T-bill return, taken as
   the ^IRX close at the start of that month divided by 1200.
4. For each asset, run an ordinary least squares regression with a constant of
   next-month excess return on the month-end variance risk premium. Use all
   pairs of consecutive month-ends available in the history window whose return
   is already known at the decision date, and require at least 24 pairs.
5. Forecast next month's excess return as the fitted constant plus the slope
   times the current month-end variance risk premium.
6. Give each asset a weight of +50% of NAV if its forecast is positive, -50% if
   negative, and 0 if the forecast is zero or cannot be computed. Hold until the
   next month-end.

Implementation notes
* A month-end is the last session of each calendar month in the window. The
  decision date is the latest one.
* The engine's forced initial decision is not a month-end. There the latest
  close stands in for the current month-end in the premium, and the pair ending
  on it is left out of the regression because it is not a full month's return.
* ^GVZ, ^OVX and ^IRX are forward-filled over missing days.
* A month-end without 21 valid daily returns has no premium and is skipped.
* If the premium has no variation in the estimation sample, the weight is 0.
* lookback = 700 sessions (about 33 month-ends), the rolling estimation window.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

ASSETS = {"GLD": "^GVZ", "USO": "^OVX"}
RATE = "^IRX"
RV_WINDOW = 21
ANNUAL_SESSIONS = 252.0
MIN_PAIRS = 24
POSITION = 0.50


class Strategy(BaseStrategy):
    universe = ["GLD", "USO", "^GVZ", "^OVX", "^IRX"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        is_last = ~prices.index.to_period("M").duplicated(keep="last")
        rate = prices[RATE].ffill()[is_last]
        # The newest month-end has no next-month return yet. Off a month-end,
        # the pair ending on the decision date is not a full month either.
        unknown = 1 if ctx.is_month_end else 2

        target: dict[str, float] = {}
        for asset, vol_index in ASSETS.items():
            close = prices[asset]
            daily = np.log(close).diff()
            realised = (daily ** 2).rolling(RV_WINDOW, min_periods=RV_WINDOW).sum()
            realised = realised * ANNUAL_SESSIONS / RV_WINDOW
            implied = (prices[vol_index].ffill() / 100.0) ** 2
            premium = (realised - implied)[is_last]

            month_close = close[is_last]
            excess = month_close.shift(-1) / month_close - 1.0 - rate / 1200.0
            sample = pd.DataFrame({"x": premium, "y": excess}).iloc[:-unknown].dropna()

            forecast = self._forecast(sample, float(premium.iloc[-1]))
            if forecast > 0.0:
                target[asset] = POSITION
            elif forecast < 0.0:
                target[asset] = -POSITION
            else:
                target[asset] = 0.0
        return target

    def _forecast(self, sample: pd.DataFrame, current: float) -> float:
        """OLS forecast at ``current``; 0.0 if it cannot be computed."""
        if len(sample) < MIN_PAIRS or not np.isfinite(current):
            return 0.0
        x = sample["x"].to_numpy(dtype=float)
        y = sample["y"].to_numpy(dtype=float)
        if np.ptp(x) == 0.0:
            return 0.0
        dx = x - x.mean()
        slope = float((dx * (y - y.mean())).sum() / (dx ** 2).sum())
        constant = float(y.mean() - slope * x.mean())
        forecast = constant + slope * current
        return float(forecast) if np.isfinite(forecast) else 0.0
