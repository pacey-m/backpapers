"""Return decomposition: dynamic sign forecast timing on SPY.

Paper: Anatolyev, S. and Gospodinov, N. (2010), "Modeling Financial Return
Dynamics via Decomposition", Journal of Business and Economic Statistics.
doi:10.1198/jbes.2010.07017

Rules (meta.json "rules"):
1. Decide on the last session of each week using SPY adjusted closes. Compute
   weekly returns from the last close of each week (week-end to week-end),
   using the available history of at most about 130 weeks.
2. Define s_t = +1 if weekly return > 0, else 0. Define a_t = |weekly return|
   divided by the mean |weekly return| over the previous 26 weeks.
3. Fit a ridge-regularised logistic regression (L2 penalty 1.0 on the slope
   coefficients, Newton iterations or 50 gradient steps) of s_t on three
   regressors: s_{t-1}, s_{t-2} (centred as +/-0.5) and (s_{t-1}-0.5)*a_{t-1}.
   Use all available weekly observations up to the decision date, with at
   least 52 observations, otherwise hold no position.
4. Compute p = fitted probability that the next week's return is positive,
   using the latest regressors (s_t, s_{t-1}, (s_t-0.5)*a_t).
5. If p > 0.5, set the SPY weight to +1.0. If p <= 0.5, set it to -1.0. No
   other instrument is traded. Cash earns nothing.
6. Expected to be short a substantial share of the time (roughly 30-45%).

Implementation notes
* Weekly closes are the last close of each calendar week in the window. The
  decision date is a week-end, so its close ends the latest (complete) week,
  and that week's return is used as the newest training label and as s_t in
  the forecast. (The engine's forced first decision is not a week-end; there
  the latest close stands in for the week-end close.)
* lookback = 660 sessions gives about 131 weekly closes (about 130 weekly
  returns); after the 26-week scaling window and two lags roughly 100
  observations remain, above the 52 minimum.
* The model has an unpenalised intercept. The objective is the negative
  log-likelihood plus 0.5 * 1.0 * (sum of squared slopes), minimised with up
  to 50 Newton iterations. If it does not converge (step size below 1e-8),
  or the system is singular, the weight is 0 (no position).
* a_t is undefined (skipped) when the 26-week mean absolute return is zero.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SCALE_WEEKS = 26
MIN_OBS = 52
L2_PENALTY = 1.0
MAX_ITER = 50
TOL = 1e-8


def _fit_logit(X: np.ndarray, y: np.ndarray) -> np.ndarray | None:
    """Ridge logistic regression by Newton's method; intercept (column 0) unpenalised."""
    k = X.shape[1]
    pen = np.diag(np.r_[0.0, np.full(k - 1, L2_PENALTY)])
    beta = np.zeros(k)
    for _ in range(MAX_ITER):
        z = np.clip(X @ beta, -30.0, 30.0)
        p = 1.0 / (1.0 + np.exp(-z))
        grad = X.T @ (p - y) + pen @ beta
        w = p * (1.0 - p)
        hess = X.T @ (X * w[:, None]) + pen
        try:
            step = np.linalg.solve(hess, grad)
        except np.linalg.LinAlgError:
            return None
        if not np.all(np.isfinite(step)):
            return None
        beta = beta - step
        if float(np.max(np.abs(step))) < TOL:
            return beta
    return None


class Strategy(BaseStrategy):
    universe = ["SPY"]
    rebalance = "W"
    lookback = 660

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices["SPY"]
        weekly = close.groupby(close.index.to_period("W")).last().dropna()
        r = weekly.pct_change().dropna().to_numpy(dtype=float)
        n = len(r)
        if n < SCALE_WEEKS + 3:
            return {"SPY": 0.0}

        s = (r > 0).astype(float)
        abs_r = np.abs(r)
        a = np.full(n, np.nan)
        for i in range(SCALE_WEEKS, n):
            m = abs_r[i - SCALE_WEEKS:i].mean()
            if m > 0:
                a[i] = abs_r[i] / m

        rows, labels = [], []
        for t in range(2, n):
            if np.isfinite(a[t - 1]):
                rows.append([1.0, s[t - 1] - 0.5, s[t - 2] - 0.5, (s[t - 1] - 0.5) * a[t - 1]])
                labels.append(s[t])
        if len(rows) < MIN_OBS or not np.isfinite(a[n - 1]):
            return {"SPY": 0.0}

        beta = _fit_logit(np.array(rows), np.array(labels))
        if beta is None or not np.all(np.isfinite(beta)):
            return {"SPY": 0.0}

        x_new = np.array([1.0, s[n - 1] - 0.5, s[n - 2] - 0.5, (s[n - 1] - 0.5) * a[n - 1]])
        z = float(np.clip(x_new @ beta, -30.0, 30.0))
        p = 1.0 / (1.0 + np.exp(-z))
        return {"SPY": 1.0 if p > 0.5 else -1.0}
