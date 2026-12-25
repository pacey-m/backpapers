"""Truncated HAR volatility timing on SPY (TR3 interquartile cap).

Paper: Zhang, C. (2026), "Forecasting S&P 500 Realized Volatility with
Upper-Tail Truncation", Frontiers in Sustainable Development 6(12), 52-63.
doi:10.54691/v65fpc15

Rules (meta.json "rules"):
1. Decision date: the last session of each week. Use the available SPY adjusted
   closes (up to about 700 sessions).
2. Daily return r_t is the close-to-close percentage return. The realized-variance
   proxy is RV_t = r_t^2, in percent squared.
3. Window: the last 600 sessions of RV (fewer if not available, but at least 250).
4. Truncation cap (TR3): c = Q75 + 1.5*(Q75 - Q25), with quantiles of RV over the
   window. Capped series x_t = min(RV_t, c).
5. Predictors at day t: x_t, the mean of x over the last 5 days including t
   (weekly), and the mean over the last 22 days including t (monthly).
6. Target: the mean of x over days t+1..t+5. Fit OLS with an intercept over all
   window dates where the target is known, using numpy lstsq.
7. Forecast v = predicted 5-day average capped variance, using predictors at the
   decision date. Floor v at 0.05 (percent squared), then convert to decimal
   variance: v/10000.
8. Expected return mu is the mean daily return of SPY over the available history
   (up to 700 sessions), as a decimal. Risk aversion gamma = 3.
9. Target SPY weight = min(1.5, max(0, mu / (gamma * v))). The remainder is cash
   (no interest). No shorting.
10. Rebalance weekly. The target weight is held until the next weekly decision.

Implementation notes
* Quantiles use numpy.percentile (linear interpolation) on the window's RV.
* The capped series x exists only inside the window, so the weekly and monthly
  predictors are rolling means of in-window x; the first 21 window dates lack a
  full monthly mean and are left out of the regression (simplest reading).
* Regression rows: window dates with all three predictors and a known target
  (the last 5 window dates have no target). The forecast uses the predictors
  at the decision date (the last window date).
* If fewer than 250 RV observations are available, or the regression fails or
  gives a non-finite forecast, the decision is skipped (return None = no change).
* lookback = 700 sessions (699 returns).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 600
MIN_OBS = 250
WEEK = 5
MONTH = 22
HORIZON = 5
IQR_MULT = 1.5
V_FLOOR = 0.05
GAMMA = 3.0
MAX_WEIGHT = 1.5


class Strategy(BaseStrategy):
    universe = ["SPY"]
    rebalance = "W"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        ret = prices["SPY"].pct_change().dropna()
        rv = (ret * 100.0) ** 2
        window = rv.iloc[-WINDOW:]
        if len(window) < MIN_OBS:
            return None

        q25, q75 = np.percentile(window.to_numpy(), [25.0, 75.0])
        cap = q75 + IQR_MULT * (q75 - q25)
        x = window.clip(upper=cap)

        daily = x
        weekly = x.rolling(WEEK).mean()
        monthly = x.rolling(MONTH).mean()
        target = x.rolling(HORIZON).mean().shift(-HORIZON)

        data = pd.DataFrame({"d": daily, "w": weekly, "m": monthly, "y": target})
        fit = data.dropna()
        if len(fit) < 4:
            return None

        X = np.column_stack([np.ones(len(fit)), fit[["d", "w", "m"]].to_numpy()])
        y = fit["y"].to_numpy()
        try:
            beta = np.linalg.lstsq(X, y, rcond=None)[0]
        except np.linalg.LinAlgError:
            return None

        last = data.iloc[-1]
        z = np.array([1.0, last["d"], last["w"], last["m"]])
        v = float(z @ beta)
        if not np.isfinite(v):
            return None
        v = max(v, V_FLOOR) / 10000.0

        mu = float(ret.mean())
        if not np.isfinite(mu):
            return None
        w = min(MAX_WEIGHT, max(0.0, mu / (GAMMA * v)))
        return {"SPY": float(w)}
