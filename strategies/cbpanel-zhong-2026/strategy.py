"""Pooled lagged-return forecasting of convertible bond ETFs.

Paper: Zhong, D., Wang, G., Wang, S. and Feng, H. (2026), "Cross-Bond Panel
Learning for Next-Day Price Forecasting of Chinese Convertible Bonds: A Reality
Check". arXiv:2610.33453. https://arxiv.org/abs/2610.33453

Rules (meta.json "rules"):
1. Universe: CWB, ICVT and FCVT. Decide after every daily close t and compute
   everything from adjusted closes up to and including t.
2. For each fund and session s, compute six features: the simple cumulative
   return over the last 1, 2, 3, 5, 10 and 20 sessions, P(s)/P(s-k) - 1. The
   target for that row is the next session's return, P(s+1)/P(s) - 1.
3. Build one pooled training set from all three funds, using every row with
   complete features whose target session s+1 falls within the last 500
   sessions up to and including t. No target later than t is used.
4. If the training set covers fewer than 250 distinct target sessions, hold
   nothing.
5. Standardise each of the six features with its mean and standard deviation
   over the pooled training rows. Fit a ridge regression by solving
   (X'X + 10 I) b = X'y, where X holds the standardised features and y the
   unscaled next-day returns. The model is refitted on every decision date.
6. The forecast for each fund is its features at t, standardised with the
   training means and standard deviations, multiplied by b. No intercept is
   added, so the average drift of the training window does not enter the
   forecast.
7. Weight each fund +1/3 if its forecast is above zero, -1/3 if it is below
   zero, and 0 if it is exactly zero or its features at t cannot be computed.
   Gross exposure is therefore at most 1.
8. Rebalance to these weights every session. Uninvested capital stays in cash.

Implementation notes
* lookback = 521 rows: 500 target sessions (the latest being t), the session
  before the first target, and 20 more rows for its longest feature. When less
  history is available, the training set is simply shorter.
* Isolated missing closes are forward-filled before computing returns; nothing
  is filled before a fund's first price.
* Standard deviations are population standard deviations. A feature with zero
  standard deviation has its standardised value set to 0.
* A full target weight vector is returned every day.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKERS = ["CWB", "ICVT", "FCVT"]
HORIZONS = (1, 2, 3, 5, 10, 20)
TRAIN_SESSIONS = 500
MIN_TARGET_SESSIONS = 250
RIDGE_PENALTY = 10.0
SLOT = 1.0 / 3.0


class Strategy(BaseStrategy):
    universe = ["CWB", "ICVT", "FCVT"]
    rebalance = "D"
    lookback = TRAIN_SESSIONS + max(HORIZONS) + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {ticker: 0.0 for ticker in TICKERS}
        closes = prices[TICKERS].ffill().to_numpy(dtype=float)
        n_rows, n_funds = closes.shape
        if n_rows < 2:
            return flat

        # features[s, fund, j] = P(s) / P(s - HORIZONS[j]) - 1
        features = np.full((n_rows, n_funds, len(HORIZONS)), np.nan)
        for j, k in enumerate(HORIZONS):
            if n_rows > k:
                features[k:, :, j] = closes[k:] / closes[:-k] - 1.0

        # Rows s whose target session s+1 is among the last TRAIN_SESSIONS rows.
        first = max(0, n_rows - 1 - TRAIN_SESSIONS)
        x_window = features[first:n_rows - 1]
        y_window = closes[first + 1:] / closes[first:n_rows - 1] - 1.0
        usable = np.isfinite(x_window).all(axis=2) & np.isfinite(y_window)
        if int(usable.any(axis=1).sum()) < MIN_TARGET_SESSIONS:
            return flat

        x_train = x_window[usable]
        y_train = y_window[usable]
        mean = x_train.mean(axis=0)
        std = x_train.std(axis=0)
        valid = std > 0.0
        scale = np.where(valid, std, 1.0)

        z_train = np.where(valid, (x_train - mean) / scale, 0.0)
        gram = z_train.T @ z_train + RIDGE_PENALTY * np.eye(len(HORIZONS))
        beta = np.linalg.solve(gram, z_train.T @ y_train)

        target = dict(flat)
        for i, ticker in enumerate(TICKERS):
            latest = features[-1, i]
            if not np.isfinite(latest).all():
                continue
            z_latest = np.where(valid, (latest - mean) / scale, 0.0)
            forecast = float(z_latest @ beta)
            if forecast > 0.0:
                target[ticker] = SLOT
            elif forecast < 0.0:
                target[ticker] = -SLOT
        return target
