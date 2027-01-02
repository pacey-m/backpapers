"""Regression-weighted moving-average momentum in S&P 500 stocks.

Paper: Duan, S. (2023), "Performance of Time-series Momentum Strategy: US
Evidence", Advances in Economics, Management and Political Sciences 35, 45-53.
doi:10.54254/2754-1169/35/20231722

Rules (meta.json "rules"):
1. Universe: the S&P 500 members on each decision date. Each stock is modelled
   separately from its own daily simple returns computed from adjusted closes.
2. Timing: decide at every daily close t and trade at the next session's close
   t+1, so the new weights first earn the return of day t+2. The model
   forecasts day t+1, which the position therefore does not hold (a delay
   forced by the engine). The first decision is at the last close of 2023, so
   trading starts in January 2024.
3. Signal: for each stock and day t, the factor is the simple moving average of
   its last 24 daily returns, including day t's return (all 24 returns must be
   present).
4. Estimation: for each stock, run an OLS regression with intercept of the
   return on day s+1 on the factor on day s. Use only pairs whose days lie
   between 2016-01-01 and 2023-12-31, and keep the intercept and slope fixed for
   all later decisions (at least 250 pairs).
5. Variance: for each stock, the variance of the residuals of that training
   regression (sum of squared residuals divided by the number of pairs minus 2),
   also kept fixed.
6. Raw weight: on each decision date, forecast = intercept + slope x current
   factor, and raw weight = forecast / residual variance. Positive is long,
   negative is short.
7. Scaling: divide every raw weight by the sum of the absolute raw weights of
   all eligible members, so that gross exposure is 100% of NAV. Members without
   an estimate or a current factor get zero weight; if no member is eligible,
   hold cash.

Implementation notes
* expanding = True keeps the training rows available at every decision. The fit
  uses only rows dated within the training window, so it gives the same
  coefficients at every decision (it is recomputed, not cached).
* The first decision that takes positions is 2023-12-29, the last session of
  2023; earlier decisions hold cash. lookback = 2000 is slightly less than the
  2,012 sessions of 2016-2023, so the reported backtest opens in mid-December
  2023 (in cash for those few sessions) and covers the minimum number of years.
* Both the factor day s and the target day s+1 lie in the training window.
  Returns are not forward-filled; pairs with a missing value are dropped.
* A stock is fitted on all the price history supplied for it, whether or not it
  was an index member then.
* A stock with zero or non-finite factor variance or residual variance is
  skipped. Tickers left out of the returned dict get weight 0.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FACTOR_DAYS = 24
TRAIN_START = "2016-01-01"
TRAIN_END = "2023-12-31"
FIRST_DECISION = "2023-12-29"  # last NYSE session of 2023
MIN_PAIRS = 250
MIN_HISTORY = 2000
GROSS = 1.0


def daily_returns(closes: np.ndarray) -> np.ndarray:
    """Simple returns per column; NaN if either close is missing."""
    return closes[1:] / closes[:-1] - 1.0


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "D"
    lookback = MIN_HISTORY
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if ctx.date < pd.Timestamp(FIRST_DECISION):
            return {}

        train = prices.loc[TRAIN_START:TRAIN_END]
        returns = daily_returns(train.to_numpy(dtype=float))
        factor = pd.DataFrame(returns).rolling(FACTOR_DAYS, min_periods=FACTOR_DAYS).mean().to_numpy()

        # Pairs: factor on day s, return on day s+1.
        x = factor[:-1]
        y = returns[1:]
        valid = np.isfinite(x) & np.isfinite(y)
        pairs = valid.sum(axis=0)
        count = np.maximum(pairs, 1)
        mean_x = np.where(valid, x, 0.0).sum(axis=0) / count
        mean_y = np.where(valid, y, 0.0).sum(axis=0) / count
        dx = np.where(valid, x - mean_x, 0.0)
        dy = np.where(valid, y - mean_y, 0.0)
        sxx = (dx * dx).sum(axis=0)
        slope = (dx * dy).sum(axis=0) / np.where(sxx > 0.0, sxx, np.nan)
        intercept = mean_y - slope * mean_x
        residuals = np.where(valid, dy - slope * dx, 0.0)
        variance = (residuals ** 2).sum(axis=0) / np.maximum(pairs - 2, 1)

        # Current factor: NaN unless all of the last 24 returns are present.
        recent = prices.iloc[-(FACTOR_DAYS + 1):].to_numpy(dtype=float)
        current = daily_returns(recent).mean(axis=0)

        forecast = intercept + slope * current
        eligible = (pairs >= MIN_PAIRS) & np.isfinite(forecast) & np.isfinite(variance) & (variance > 0.0)
        raw = np.where(eligible, forecast, 0.0) / np.where(eligible, variance, 1.0)
        total = float(np.abs(raw).sum())
        if not np.isfinite(total) or total <= 0.0:
            return {}
        target = GROSS * raw / total
        return {ticker: float(w) for ticker, w, ok in zip(prices.columns, target, eligible) if ok}
