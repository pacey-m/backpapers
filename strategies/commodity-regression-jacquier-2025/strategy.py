"""Commodity futures forecasts from a full regression on momentum Sharpe signals.

Paper: Jacquier, A., Muhle-Karbe, J. and Mulligan, J. (2025), "In-Sample and
Out-of-Sample Sharpe Ratios for Linear Predictive Models", arXiv:2501.03938.
https://arxiv.org/abs/2501.03938

Rules (meta.json "rules"):
1. Universe: CL=F, HO=F, GC=F, SI=F, HG=F, KT=F, CJ=F and YO=F. For each market
   take daily close-to-close percentage returns of the front contract
   (back-adjusted series).
2. On each day t, compute three signals for each market: the Sharpe ratio (mean
   of daily returns divided by their sample standard deviation) over the last 5,
   252 and 1260 daily returns, each window ending on day t (window lengths in
   sessions and the exact formula are our choice). This gives 24 signals, and
   every market's forecast uses all of them.
3. Standardise each of the 24 signals to mean zero and unit variance, using its
   mean and standard deviation over the training sample of the current fit (the
   choice of sample is ours). Apply the same two numbers to the signals of the
   decision day.
4. Fit one ordinary least squares regression per market: the return of day t+1 on
   an intercept and the 24 standardised signals of day t (25 regressors). No
   penalty, no shrinkage, no selection of signals.
5. Refit once a month: decisions in a calendar month use a fit made on data up to
   the last session of the previous month. The training sample is the most recent
   2520 pairs of signals and next-day return (10 years), or all pairs if fewer
   exist, and at least 756 pairs are required; until then hold nothing (monthly
   refit, the rolling window and the minimum are our choice).
6. Each day, compute the raw positions as the inverse of the covariance matrix of
   the training residuals times the vector of forecast returns (intercept plus
   coefficients times the day's standardised signals). Positions can be long or
   short and are rebalanced daily.
7. Scale the raw positions by one constant, set at each monthly fit so that the
   average sum of absolute positions over the training sample equals 1. If a
   day's sum of absolute weights exceeds 2, shrink all weights proportionally to
   2 (our choice; the paper sets no leverage).

Implementation notes
* A market with no price on a session has its price forward-filled (return 0).
  The common sample starts where all eight markets have prices.
* A window whose returns are all equal (zero standard deviation) gives a signal
  of 0. A signal that is constant over the training sample is standardised to 0.
* No state is kept: the fit is recomputed at every decision from the data up to
  the last session of the previous calendar month, so it changes only once a
  month. This also applies when the decision date is itself a month-end.
* The residual covariance is E'E / (n - 25); the scale constant of rule 7 makes
  the divisor irrelevant. A pseudo-inverse is used if the matrix is singular.
* The strategy uses all history so far (expanding = True). lookback is the 1260
  returns of the longest signal, 756 training pairs, one extra price and up to 23
  sessions of the current month, so the first decision can already be fitted.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOWS = (5, 252, 1260)
TRAIN_PAIRS = 2520
MIN_PAIRS = 756
MONTH_SESSIONS = 23
TARGET_GROSS = 1.0
MAX_GROSS = 2.0


def sharpe_signals(returns: pd.DataFrame) -> np.ndarray:
    """Rolling Sharpe ratios, one column per (window, market); NaN until a window is full."""
    blocks = []
    for window in WINDOWS:
        rolling = returns.rolling(window)
        std = rolling.std()
        flat = (rolling.max() == rolling.min()) | (std <= 0.0)
        blocks.append((rolling.mean() / std).mask(flat, 0.0).to_numpy())
    return np.hstack(blocks)


class Strategy(BaseStrategy):
    universe = ["CL=F", "HO=F", "GC=F", "SI=F", "HG=F", "KT=F", "CJ=F", "YO=F"]
    rebalance = "D"
    lookback = max(WINDOWS) + MIN_PAIRS + 1 + MONTH_SESSIONS
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        nothing = {t: 0.0 for t in self.universe}
        closes = prices[self.universe].ffill().dropna()
        returns = closes.pct_change().iloc[1:]

        # Row of the last return in an earlier calendar month (the fit date).
        earlier = closes.index.to_period("M") < ctx.date.to_period("M")
        fit_row = int(earlier.sum()) - 2
        # Signals at rows [first, fit_row) predict the returns one row later.
        first = max(max(WINDOWS) - 1, fit_row - TRAIN_PAIRS)
        pairs = fit_row - first
        if pairs < MIN_PAIRS:
            return nothing

        signals = sharpe_signals(returns)
        train = signals[first:fit_row]
        target = returns.to_numpy()[first + 1:fit_row + 1]

        mean = train.mean(axis=0)
        std = train.std(axis=0, ddof=1)
        usable = (np.ptp(train, axis=0) > 0.0) & (std > 0.0)
        divisor = np.where(usable, std, 1.0)
        x_train = np.where(usable, (train - mean) / divisor, 0.0)
        x_today = np.where(usable, (signals[-1] - mean) / divisor, 0.0)

        design = np.column_stack([np.ones(pairs), x_train])
        coef = np.linalg.lstsq(design, target, rcond=None)[0]
        fitted = design @ coef
        residuals = target - fitted
        sigma = residuals.T @ residuals / (pairs - design.shape[1])

        if np.linalg.matrix_rank(sigma) < len(self.universe):
            inverse = np.linalg.pinv(sigma)
        else:
            inverse = np.linalg.inv(sigma)

        # The covariance matrix is symmetric, so each row is inverse @ forecast.
        train_gross = float(np.abs(fitted @ inverse).sum(axis=1).mean())
        if not np.isfinite(train_gross) or train_gross <= 0.0:
            return nothing

        forecast = np.concatenate([[1.0], x_today]) @ coef
        position = inverse @ forecast * (TARGET_GROSS / train_gross)
        if not np.isfinite(position).all():
            return nothing

        gross = float(np.abs(position).sum())
        if gross > MAX_GROSS:
            position = position * (MAX_GROSS / gross)
        return {t: float(w) for t, w in zip(self.universe, position)}
