"""Momentum-of-predictability volatility forecast timing of SPY.

Paper: Zhang, Y., Ma, F., Wang, T. and Liu, L. (2019), "Out-of-sample
volatility prediction: A new mixed-frequency approach", Journal of
Forecasting. doi:10.1002/for.2590

Rules (meta.json "rules"):
1. Data: daily adjusted closes of SPY. Compute daily log returns r_t and the
   realized-variance proxy RV_t = r_t^2, because intraday realized volatility
   is not available. Use all available history up to the decision date, at
   most about 700 sessions.
2. Target to forecast at date t: Y_t = mean of RV over the next 5 sessions
   (t+1..t+5).
3. Model G (GARCH-class): GARCH(1,1) variance recursion with fixed parameters
   alpha=0.09 and beta=0.90, and omega = (1-alpha-beta) * V, where V is the
   sample mean of r^2 over the window. Initialise the variance at V. The 5-day
   forecast at t is the average over k=1..5 of
   V + (alpha+beta)^(k-1) * (sigma2_{t+1} - V), where sigma2_{t+1} is the
   one-step variance forecast made at t.
4. Model H (HAR-RV-type): OLS regression of Y_s on a constant, RV_s, the 5-day
   mean of RV ending at s, and the 22-day mean of RV ending at s. Fit it once
   per decision date on all dates s in the window whose target Y_s is fully
   known by the decision date. Forecast at t = fitted value using the
   regressors at t.
5. Momentum of predictability: for every date s among the last 60 sessions
   whose target Y_s is known by the decision date, compute the squared error
   of each model's forecast (Model H using the coefficients fitted on the
   current window). Select the model with the lower mean squared error over
   those dates.
6. Let F_t be the selected model's forecast at the decision date t. Build the
   same selected-model forecast series over the previous 252 sessions (using
   the selection at the decision date, to keep it simple). Compute
   M = median of that series.
7. Rebalance on the last session of each week. If F_t < M, hold 100% SPY.
   Otherwise hold 0% (cash, earning nothing).
8. Need at least 300 sessions of history before the first signal; before
   that, hold nothing.

Implementation notes
* Returns are indexed 0..n-1, the last one being the decision date t. Y_s is
  known when s + 5 <= n - 1, so HAR is fitted on dates 21 <= s <= n-6 (21 is
  the first date with a full 22-day mean).
* Model G: one pass of the recursion sigma2_{s+1} = omega + alpha*r_s^2 +
  beta*sigma2_s with sigma2_0 = V gives the forecasts for every date.
* "Last 60 sessions" = the 60 sessions ending at t (t included); of those,
  only the ones with a known target (s <= n-6) are evaluated. Ties in MSE
  select Model G.
* "Previous 252 sessions" = the 252 sessions before t (t excluded).
* If the data is insufficient (fewer than 300 price rows) the strategy holds
  nothing; if the inputs are non-finite or the OLS design is rank-deficient,
  it returns None (keep the previous position; cash at the start).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

ALPHA = 0.09
BETA = 0.90
HORIZON = 5
HAR_SHORT = 5
HAR_LONG = 22
EVAL_WINDOW = 60
MEDIAN_WINDOW = 252
MIN_HISTORY = 300


class Strategy(BaseStrategy):
    universe = ["SPY"]
    rebalance = "W"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        p = prices["SPY"].dropna().to_numpy(dtype=float)
        if len(p) < MIN_HISTORY:
            return {"SPY": 0.0}
        if not np.all(np.isfinite(p)) or np.any(p <= 0.0):
            return None

        r = np.diff(np.log(p))
        rv = r ** 2
        n = len(rv)
        c = np.concatenate([[0.0], np.cumsum(rv)])
        idx = np.arange(n)

        # Model G: GARCH(1,1) with fixed parameters, one pass.
        v = float(rv.mean())
        omega = (1.0 - ALPHA - BETA) * v
        phi = ALPHA + BETA
        h1 = np.empty(n)  # h1[s] = sigma2_{s+1}, the one-step forecast made at s
        sigma2 = v
        for s in range(n):
            sigma2 = omega + ALPHA * rv[s] + BETA * sigma2
            h1[s] = sigma2
        decay = float(np.mean(phi ** np.arange(HORIZON)))
        g = v + (h1 - v) * decay

        # Model H: HAR regressors (valid for s >= HAR_LONG - 1).
        first = HAR_LONG - 1
        s_all = idx[first:]
        rv5 = (c[s_all + 1] - c[s_all + 1 - HAR_SHORT]) / HAR_SHORT
        rv22 = (c[s_all + 1] - c[s_all + 1 - HAR_LONG]) / HAR_LONG
        x_all = np.column_stack([np.ones(len(s_all)), rv[s_all], rv5, rv22])

        last_known = n - 1 - HORIZON
        fit_s = np.arange(first, last_known + 1)
        if len(fit_s) < 10:
            return None
        y_fit = (c[fit_s + 1 + HORIZON] - c[fit_s + 1]) / HORIZON
        x_fit = x_all[fit_s - first]
        if np.linalg.matrix_rank(x_fit) < x_fit.shape[1]:
            return None
        coef = np.linalg.lstsq(x_fit, y_fit, rcond=None)[0]
        h = np.full(n, np.nan)
        h[first:] = x_all @ coef

        # Momentum of predictability: MSE over the last 60 sessions with known targets.
        eval_s = np.arange(max(n - EVAL_WINDOW, first), last_known + 1)
        if len(eval_s) == 0:
            return None
        y_eval = (c[eval_s + 1 + HORIZON] - c[eval_s + 1]) / HORIZON
        mse_g = float(np.mean((g[eval_s] - y_eval) ** 2))
        mse_h = float(np.mean((h[eval_s] - y_eval) ** 2))
        selected = h if mse_h < mse_g else g

        # Threshold: median of the selected forecast over the previous 252 sessions.
        start = max(n - 1 - MEDIAN_WINDOW, first)
        past = selected[start:n - 1]
        f_t = float(selected[n - 1])
        if len(past) == 0 or not np.all(np.isfinite(past)) or not np.isfinite(f_t):
            return None
        m = float(np.median(past))

        return {"SPY": 1.0 if f_t < m else 0.0}
