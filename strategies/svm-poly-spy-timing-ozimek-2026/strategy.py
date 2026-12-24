"""Polynomial-kernel classifier timing on the S&P 500.

Paper: Ozimek, K. (2026), "Regime-conditional Distributional Comparison of
Trading Strategies: A GAMLSS/ZAGA Framework Applied to the S&P 500", SSRN.
doi:10.2139/ssrn.7058418

Rules (meta.json "rules"):
1. Each session t, build features from SPY adjusted closes: the simple daily
   returns of days t-4..t (5 lags), each divided by the standard deviation of
   daily returns over the training window.
2. Training set: the most recent 500 sessions up to t. Each sample uses the 5
   lagged returns ending on day s as features and the sign (+1 if return on
   s+1 > 0, else -1) as the label. Only samples whose label day is at or before
   t are used.
3. Fit a least-squares kernel classifier with a degree-2 polynomial kernel
   K(x,y) = (1 + x.y)^2. Solve (K + lambda*I) alpha = labels with lambda = 1.0,
   using numpy.linalg.solve.
4. Compute the score for today's feature vector as the kernel row times alpha.
5. If the score is above 0, the target weight in SPY is 1.0. Otherwise the
   weight is 0 (cash, no short). Rebalance daily; the trade executes at the
   next close.
6. Expected to be out of the market roughly 40-50% of the time. There are no
   signals until at least 520 sessions of history are available.

Implementation notes
* Training samples: the 500 feature days s = t-500 .. t-1, so every label day
  s+1 is at or before t. Each sample's features are the returns of s-4..s.
* "Standard deviation over the training window" is read as the sample standard
  deviation (ddof=1) of the 500 daily returns ending at t (days t-499..t). No
  mean is subtracted from the features; the same scale is applied to the
  training features and to today's features.
* With fewer than 520 rows of prices there is no signal and the weight is 0.
* If the solve fails (singular matrix), the standard deviation is zero, or any
  input is not finite, the previous position is kept (return None).
* lookback = 700 sessions; only the most recent ~506 rows are used.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TRAIN = 500
LAGS = 5
RIDGE = 1.0
MIN_HISTORY = 520


class Strategy(BaseStrategy):
    universe = ["SPY"]
    rebalance = "D"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        close = prices["SPY"].to_numpy(dtype=float)
        n = len(close)
        if n < MIN_HISTORY:
            return {"SPY": 0.0}

        r = np.full(n, np.nan)
        r[1:] = close[1:] / close[:-1] - 1.0  # r[i] = return of day i; day t is n-1

        sd = float(np.std(r[n - TRAIN:], ddof=1))
        if not np.isfinite(sd) or sd <= 0.0:
            return None

        s = np.arange(n - 1 - TRAIN, n - 1)  # feature days; labels on s+1 <= t
        x_train = np.column_stack([r[s - k] for k in range(LAGS)]) / sd
        labels = np.where(r[s + 1] > 0.0, 1.0, -1.0)
        x_today = np.array([r[n - 1 - k] for k in range(LAGS)]) / sd
        if not (np.all(np.isfinite(x_train)) and np.all(np.isfinite(x_today))):
            return None

        kernel = (1.0 + x_train @ x_train.T) ** 2
        try:
            alpha = np.linalg.solve(kernel + RIDGE * np.eye(TRAIN), labels)
        except np.linalg.LinAlgError:
            return None

        score = float(((1.0 + x_train @ x_today) ** 2) @ alpha)
        if not np.isfinite(score):
            return None
        return {"SPY": 1.0 if score > 0.0 else 0.0}
