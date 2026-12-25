"""Pooled lagged-return ridge forecast across futures.

Paper: Zhong, D., Wang, G., Wang, S. and Feng, H. (2026), "Cross-Bond Panel
Learning for Next-Day Price Forecasting of Chinese Convertible Bonds: A Reality
Check". arXiv:2610.33453. https://arxiv.org/abs/2610.33453

Rules (meta.json "rules"):
1. Universe: ES=F, NQ=F, ZN=F, ZB=F, CL=F, NG=F, GC=F, HG=F, ZC=F, ZS=F, LE=F,
   6E=F and 6J=F. The strategy runs on every session using closes up to and
   including the decision date t.
2. For each market, daily return r(s) = P(s)/P(s-1) - 1 on forward-filled closes.
   Volatility sigma(s) is the sample standard deviation of the 60 daily returns
   ending at s.
3. Features at date s, for h in {1, 2, 3, 5, 10, 20} sessions:
   x_h(s) = (P(s)/P(s-h) - 1) / (sigma(s) * sqrt(h)), clipped to -5..+5.
4. Target for date s: y(s) = r(s+2) / sigma(s), clipped to -5..+5. This is the
   one-session return from the close of s+1 to the close of s+2, which is what a
   position decided at s can earn.
5. Training sample at decision date t: every (market, date s) pair with complete
   features and target, for the 500 most recent dates s whose target is already
   known (s no later than t-2). All markets are pooled, with no market
   identifiers. If fewer than 250 such dates exist, hold no positions.
6. Standardise each of the six features with the mean and standard deviation of
   the pooled training sample. Fit a ridge regression of y on the standardised
   features by minimising the sum of squared errors plus 10 times the sum of
   squared slope coefficients. The intercept is not penalised. Refit on every
   decision date.
7. For each market with complete features at t and a positive sigma(t), compute
   the forecast from x(t), standardised with the training means and standard
   deviations.
8. Position direction is +1 if the forecast is positive, -1 if it is negative and
   0 if it is exactly zero.
9. Weight of market i = 1.5 * direction_i * (1/sigma_i(t)) / (sum of 1/sigma_j(t)
   over all markets with a forecast). Gross notional exposure is therefore 150%
   of NAV (less only if a forecast is exactly zero). Markets without a forecast
   get weight 0.

Implementation notes
* The training dates are the 500 rows of the window ending at t-2. A date counts
  towards the 250 minimum if at least one market has a complete row.
* A return that is not finite (a zero price) is treated as missing, so sigma
  needs all 60 returns to be finite. Finite returns are used as they are.
* The standard deviation used to standardise the features is the population one.
  A feature with zero standard deviation is standardised to 0.
* The ridge is solved in closed form on the centred target; the intercept is the
  mean target.
* lookback = 570 covers the 562 rows needed (500 training dates, 2 rows for the
  target and 60 for the first sigma), with a few spare rows for forward filling.
* The full target weights are returned on every session.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

HORIZONS = (1, 2, 3, 5, 10, 20)
VOL_WINDOW = 60
CLIP = 5.0
TARGET_LEAD = 2
TRAIN_DATES = 500
MIN_TRAIN_DATES = 250
RIDGE_PENALTY = 10.0
GROSS = 1.5


def _finite(frame: pd.DataFrame) -> pd.DataFrame:
    """Turn infinite values into NaN."""
    return frame.replace([np.inf, -np.inf], np.nan)


class Strategy(BaseStrategy):
    universe = [
        "ES=F", "NQ=F", "ZN=F", "ZB=F", "CL=F", "NG=F", "GC=F",
        "HG=F", "ZC=F", "ZS=F", "LE=F", "6E=F", "6J=F",
    ]
    rebalance = "D"
    lookback = 570

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}
        closes = prices[self.universe].ffill()
        n_dates, n_markets = closes.shape
        if n_dates <= TARGET_LEAD:
            return flat

        returns = _finite(closes / closes.shift(1) - 1.0)
        sigma = returns.rolling(VOL_WINDOW).std()
        sigma = sigma.where(sigma > 0.0)

        features = []
        for h in HORIZONS:
            raw = (closes / closes.shift(h) - 1.0) / (sigma * math.sqrt(h))
            features.append(_finite(raw).clip(-CLIP, CLIP).to_numpy(dtype=float))
        x = np.stack(features, axis=2)  # (date, market, feature)
        target = _finite(returns.shift(-TARGET_LEAD) / sigma).clip(-CLIP, CLIP)
        y = target.to_numpy(dtype=float)

        # Dates whose target is already known: the last TRAIN_DATES ending at t-2.
        end = n_dates - TARGET_LEAD
        start = max(end - TRAIN_DATES, 0)
        x_train = x[start:end].reshape(-1, len(HORIZONS))
        y_train = y[start:end].reshape(-1)
        complete = np.isfinite(x_train).all(axis=1) & np.isfinite(y_train)
        dates_used = int(complete.reshape(-1, n_markets).any(axis=1).sum())
        if dates_used < MIN_TRAIN_DATES:
            return flat
        x_train = x_train[complete]
        y_train = y_train[complete]

        mean = x_train.mean(axis=0)
        std = x_train.std(axis=0)
        usable = std > 0.0
        scale = np.where(usable, std, 1.0)
        z = np.where(usable, (x_train - mean) / scale, 0.0)
        y_mean = y_train.mean()
        gram = z.T @ z + RIDGE_PENALTY * np.eye(len(HORIZONS))
        beta = np.linalg.solve(gram, z.T @ (y_train - y_mean))

        sigma_t = sigma.iloc[-1].to_numpy(dtype=float)
        x_t = x[-1]
        has_forecast = np.isfinite(x_t).all(axis=1) & np.isfinite(sigma_t)
        if not has_forecast.any():
            return flat
        z_t = np.where(usable, (x_t[has_forecast] - mean) / scale, 0.0)
        direction = np.sign(y_mean + z_t @ beta)
        inverse_vol = 1.0 / sigma_t[has_forecast]
        sized = GROSS * direction * inverse_vol / inverse_vol.sum()

        names = [t for t, ok in zip(self.universe, has_forecast) if ok]
        result = dict(flat)
        for ticker, weight in zip(names, sized):
            result[ticker] = float(weight)
        return result
