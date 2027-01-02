"""Pooled panel regression on commodity momentum Sharpe signals.

Paper: Jacquier, A., Muhle-Karbe, J. and Mulligan, J. (2025), "In-Sample and
Out-of-Sample Sharpe Ratios for Linear Predictive Models", arXiv:2501.03938.
https://arxiv.org/abs/2501.03938

Rules (meta.json "rules"):
1. Trade eight commodity futures, long or short: HG=F, HO=F, CL=F, GC=F, SI=F,
   KT=F, CJ=F and YO=F. Decide at every daily close.
2. For each future, take daily returns as the close-to-close percentage change
   of its back-adjusted price.
3. For each future and each session, compute three signals from its own returns
   up to and including that session: the mean daily return divided by the sample
   standard deviation of daily returns over the last 5, 252 and 1260 sessions
   (our choice of formula and session counts; a zero standard deviation gives a
   signal of 0).
4. Standardise each of the 24 signal series (future by horizon) to mean zero and
   unit variance, using that series' mean and standard deviation over all
   sessions up to the decision date on which all signals of all eight futures
   exist (our choice of window).
5. Fit one pooled regression of each future's next-session return on its own
   three standardised signals, with a single coefficient per horizon shared by
   all eight futures and no intercept (3 parameters in total).
6. Estimate the three coefficients by ordinary least squares, refitted at every
   decision on an expanding window: all pairs of signals at session u and returns
   at session u+1 for which u+1 is no later than the decision date (our choice).
   Hold cash until at least 252 such sessions exist, which needs 1513 sessions of
   prices (our choice of minimum).
7. The forecast for each future is the three coefficients times its current
   standardised signals. The raw portfolio is the inverse of the 8x8 sample
   covariance matrix of the regression residuals (same window) multiplied by the
   vector of forecasts.
8. Multiply the raw portfolio by one constant so that gross exposure (sum of
   absolute weights) would have averaged 1.0 over the estimation window and
   decision date, computed with the current coefficients and covariance. If the
   current gross exposure then exceeds 2.0, scale all weights down
   proportionally to 2.0 (our choice).

Implementation notes
* ``expanding = True``: every decision uses all prices since the history begins.
* A missing price is forward-filled, which gives a zero return (our choice).
* Standard deviations and the residual covariance use ddof=1. A rolling standard
  deviation at or below 1e-12 counts as zero.
* A standardised series with zero variance is set to 0.
* A singular covariance matrix is inverted with the pseudo-inverse. If the
  average raw gross exposure is zero or not finite, the strategy holds cash.
* The gross cap is set a hair below 2.0 so rounding cannot push it above.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKERS = ["HG=F", "HO=F", "CL=F", "GC=F", "SI=F", "KT=F", "CJ=F", "YO=F"]
HORIZONS = (5, 252, 1260)
MIN_PAIRS = 252
MIN_PRICES = 1513
TARGET_GROSS = 1.0
MAX_GROSS = 2.0 - 1e-9
ZERO_STD = 1e-12


def _signals(returns: pd.DataFrame) -> np.ndarray:
    """Rolling Sharpe ratios, shape (sessions, futures, horizons); NaN until a window is full."""
    tables = []
    for horizon in HORIZONS:
        window = returns.rolling(horizon)
        mean = window.mean()
        std = window.std()
        ratio = (mean / std).where(std > ZERO_STD, 0.0)
        tables.append(ratio.where(mean.notna() & std.notna()).to_numpy())
    return np.stack(tables, axis=2)


class Strategy(BaseStrategy):
    universe = list(TICKERS)
    rebalance = "D"
    lookback = MIN_PRICES
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        cash = {ticker: 0.0 for ticker in self.universe}

        closes = prices[self.universe].ffill().dropna()
        if len(closes) < MIN_PRICES:
            return cash
        returns = (closes / closes.shift(1) - 1.0).iloc[1:]

        signals = _signals(returns)
        valid = np.isfinite(signals).all(axis=(1, 2))
        if not valid[-1]:
            return cash
        signals = signals[valid]
        realised = returns.to_numpy()[valid]
        if len(signals) - 1 < MIN_PAIRS:
            return cash

        # Standardise each future-by-horizon series over all sessions with signals.
        mean = signals.mean(axis=0)
        std = signals.std(axis=0, ddof=1)
        z = np.where(std > ZERO_STD, (signals - mean) / np.where(std > ZERO_STD, std, 1.0), 0.0)

        # Pooled OLS without intercept: signals at u against returns at u+1.
        x = z[:-1]
        y = realised[1:]
        beta = np.linalg.lstsq(x.reshape(-1, len(HORIZONS)), y.reshape(-1), rcond=None)[0]

        residuals = y - x @ beta
        covariance = np.cov(residuals, rowvar=False)
        forecasts = z @ beta  # (sessions, futures); the last row is the decision date
        try:
            raw = np.linalg.solve(covariance, forecasts.T).T
        except np.linalg.LinAlgError:
            raw = (np.linalg.pinv(covariance) @ forecasts.T).T

        mean_gross = float(np.abs(raw).sum(axis=1).mean())
        if not np.isfinite(mean_gross) or mean_gross <= 0.0:
            return cash
        target = raw[-1] * (TARGET_GROSS / mean_gross)

        gross = float(np.abs(target).sum())
        if gross > MAX_GROSS:
            target = target * (MAX_GROSS / gross)
        if not np.isfinite(target).all():
            return cash
        return {ticker: float(weight) for ticker, weight in zip(self.universe, target)}
