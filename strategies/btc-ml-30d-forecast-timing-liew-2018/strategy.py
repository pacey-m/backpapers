"""Bitcoin 30-day return forecast timing with rolling regularised regression.

Paper: Liew, J. K.-S., Li, R., Budavari, T. and Sharma, A. (2018),
"Crypto-Currency Investing Examined", The Journal of British Blockchain
Association 2(2). doi:10.31585/jbba-2-2-(2)2019

Rules (meta.json "rules"):
1. Use daily closes of BTC-USD (UTC calendar days). Decide each day (D) using
   the history up to and including that day. The trade fills at the next close.
2. Features on day t, all using closes up to and including day t: (1) 10-day
   return, (2) 30-day return, (3) close / 10-day SMA - 1, (4) close / 30-day
   SMA - 1, (5) standard deviation of daily returns over the last 15 days,
   (6) standard deviation of daily returns over the last 30 days.
3. Target for a past day s: P[s+30] / P[s] - 1, usable only if s+30 <= t
   (no leakage).
4. Training set: all days s with a complete feature vector and a known target,
   within the last ~700 days of history. Require at least 100 training rows,
   otherwise hold no position (weight 0).
5. Standardise each feature by the training mean and standard deviation. Fit a
   ridge regression in numpy with an intercept, lambda = 10 on standardised
   features, using the closed-form solution.
6. Predict the 30-day return from today's standardised features. If the
   prediction is > 0, set the BTC-USD weight to 1.0. Otherwise set it to 0
   (cash, no interest).
7. Never short and never lever. Expected to be flat about 30-50% of the time.

Implementation notes
* "The last ~700 days of history" is the lookback window itself: lookback = 700
  calendar days (rows). Within it, training rows are days s whose six features
  are all defined and with s + 30 <= t (target P[s+30]/P[s] - 1 computed with a
  -30 shift inside the window, so only closes up to t are used). Rows with any
  NaN are dropped.
* The daily-return standard deviations in features (5) and (6) use the sample
  standard deviation (pandas default, ddof=1). Standardisation uses the training
  mean and population standard deviation (numpy default, ddof=0); a feature with
  zero training spread is divided by 1 instead.
* Ridge: beta = (X'X + lambda * P)^-1 X'y, with X = [1, standardised features]
  and P = diag(0, 1, ..., 1), so the intercept is not penalised. Solved with
  np.linalg.solve.
* If today's feature vector or the prediction is not finite, the weight is 0.
  The target weight (1.0 or 0.0) is returned every day; a fully invested
  single-asset position stays at 1.0 as it drifts, so no extra trading occurs.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "BTC-USD"
HORIZON = 30
MIN_TRAIN_ROWS = 100
RIDGE_LAMBDA = 10.0


class Strategy(BaseStrategy):
    universe = ["BTC-USD"]
    rebalance = "D"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        p = prices[TICKER].astype(float)
        ret = p.pct_change()
        feats = pd.DataFrame({
            "r10": p / p.shift(10) - 1.0,
            "r30": p / p.shift(30) - 1.0,
            "sma10": p / p.rolling(10).mean() - 1.0,
            "sma30": p / p.rolling(30).mean() - 1.0,
            "sd15": ret.rolling(15).std(),
            "sd30": ret.rolling(30).std(),
        })
        target = (p.shift(-HORIZON) / p - 1.0).rename("y")

        train = pd.concat([feats, target], axis=1)
        train = train.replace([np.inf, -np.inf], np.nan).dropna()
        if len(train) < MIN_TRAIN_ROWS:
            return {TICKER: 0.0}

        x_today = feats.iloc[-1].to_numpy(dtype=float)
        if not np.all(np.isfinite(x_today)):
            return {TICKER: 0.0}

        x = train[feats.columns].to_numpy(dtype=float)
        y = train["y"].to_numpy(dtype=float)
        mu = x.mean(axis=0)
        sd = x.std(axis=0)
        sd = np.where(sd > 0.0, sd, 1.0)
        z = (x - mu) / sd

        design = np.column_stack([np.ones(len(z)), z])
        penalty = np.eye(design.shape[1]) * RIDGE_LAMBDA
        penalty[0, 0] = 0.0
        beta = np.linalg.solve(design.T @ design + penalty, design.T @ y)

        z_today = (x_today - mu) / sd
        pred = float(beta[0] + z_today @ beta[1:])
        if not np.isfinite(pred) or pred <= 0.0:
            return {TICKER: 0.0}
        return {TICKER: 1.0}
