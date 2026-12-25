"""Sector return forecasts in a Black-Litterman portfolio.

Paper: Bessler, W. and Wolff, D. (2024), "Portfolio Optimization with Sector
Return Prediction Models", Journal of Risk and Financial Management 17, 254.
doi:10.3390/jrfm17060254

Rules (meta.json "rules"):
1. Traded sectors: XLE, XLI, XLY, XLV, XLK, XLF. Decide at the last session of
   each month t. Use at most the last 700 sessions of daily closes,
   forward-filling missing values of the yield indices. If fewer than 650
   sessions are available, hold nothing.
2. Predictors for a sector at any session s, using only data up to s. (1) Sum of
   the sector's squared daily returns over the last 21 sessions. (2) TLT
   21-session return. (3) Term spread: (^TNX - ^IRX)/100 at s. (4) LQD
   21-session return minus TLT 21-session return. (5) UUP 21-session log change.
   (6) USO 21-session log change.
3. (7) Moving-average signal: 1 if the sector close at s is at or above the mean
   of its 12 closes at s, s-21, ..., s-231, otherwise 0. (8) Momentum signal: 1
   if the close at s is at or above the close at s-252, otherwise 0.
4. (9) Relative strength index: sum of the sector's positive daily price changes
   over the last 21 sessions divided by the sum of absolute daily price changes
   over the same days. (10) Relative strength: sector 126-session return minus
   SPY 126-session return. (11) SPY 21-session log return.
5. Target at s: the sector's simple return from s to s+21 minus
   (^IRX at s)/100/12.
6. Training observations for a forecast made at session u: sessions s = u-21,
   u-26, u-31, ... (every 5 sessions, going back), as long as s has 252 prior
   sessions available. Their 21-session targets overlap. At least 24
   observations are required.
7. Three-pass regression filter with one factor, run separately for each sector.
   Standardise each predictor with its mean and standard deviation over the
   training observations (apply the same values to session u), and drop
   predictors that are constant in the sample. Pass 1: for each predictor,
   regress it over time on the target (with intercept) and keep the slope phi.
8. Pass 2: for each training session and for session u, regress across
   predictors that session's standardised predictor values on the phi slopes
   (with intercept); the slope is the factor value F. Pass 3: regress the target
   on F over the training observations (with intercept). The forecast is
   intercept + slope x F at u.
9. Forecast reliability: for each sector compute the mean squared error of the
   same forecasting procedure at the 12 past sessions u = t-21k (k = 1..12),
   each using only data known at u, against the realised target from u to u+21.
   These 12 errors form the diagonal matrix Omega (floor each at 1e-6).
10. Covariance Sigma: sample covariance of the six sectors' daily returns over
    the last 504 sessions, multiplied by 21.
11. Black-Litterman: reference weights w_ref = 1/6 each; implied returns
    Pi = 5 x Sigma x w_ref; tau = 0.1; views Q = the six forecasts at t with
    P = identity. mu = inv(inv(tau Sigma) + inv(Omega)) x
    (inv(tau Sigma) Pi + inv(Omega) Q).
    Sigma_BL = Sigma + inv(inv(tau Sigma) + inv(Omega)).
12. Weights w = inv(5 x Sigma_BL) x mu, with no constraint on sign or sum. If
    the sum of absolute weights exceeds 2, scale all weights down
    proportionally to 2. Capital not invested stays in cash. Hold until the
    next month-end.

Implementation notes
* Sessions are integer positions in the price window; t is the last row. A
  session s "has 252 prior sessions" when its position is at least 252.
* SPY, TLT, LQD, UUP, USO, ^TNX and ^IRX are signal inputs only and are never
  traded. The yield indices are quoted in percent.
* "Hold nothing" is also applied if any forecast date has fewer than 24
  training observations, or if an input is missing after forward-filling.
* If the target, the phi slopes or the factor F has (about) zero variance, or
  every predictor is constant, the forecast is the training mean of the target.
* The relative strength index is set to 0.5 if the price did not change at all
  over its 21 sessions.
* The engine's one forced initial decision is not a month-end; the same
  calculation is run there with the latest close as t.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SECTORS = ["XLE", "XLI", "XLY", "XLV", "XLK", "XLF"]
SIGNAL_ONLY = ["SPY", "TLT", "LQD", "UUP", "USO", "^TNX", "^IRX"]
YIELDS = ["^TNX", "^IRX"]

MAX_ROWS = 700
MIN_ROWS = 650
MONTH = 21
HALF_YEAR = 126
YEAR = 252
MA_POINTS = 12
TRAIN_STEP = 5
MIN_OBS = 24
ERROR_MONTHS = 12
OMEGA_FLOOR = 1e-6
COV_WINDOW = 504
RISK_AVERSION = 5.0
TAU = 0.1
MAX_GROSS = 2.0
TOL = 1e-12


def _predictors(prices: pd.DataFrame, yields: pd.DataFrame, sector: str) -> np.ndarray:
    """The 11 predictors of one sector at every session (rows) of the window."""
    close = prices[sector]
    spy = prices["SPY"]
    tlt = prices["TLT"]
    lqd = prices["LQD"]

    daily = close.pct_change()
    variance = (daily ** 2).rolling(MONTH).sum()
    tlt_return = tlt / tlt.shift(MONTH) - 1.0
    term_spread = (yields["^TNX"] - yields["^IRX"]) / 100.0
    default_spread = (lqd / lqd.shift(MONTH) - 1.0) - tlt_return
    dollar = np.log(prices["UUP"] / prices["UUP"].shift(MONTH))
    oil = np.log(prices["USO"] / prices["USO"].shift(MONTH))

    average = sum(close.shift(MONTH * j) for j in range(MA_POINTS)) / MA_POINTS
    ma_signal = (close >= average).astype(float)
    momentum = (close >= close.shift(YEAR)).astype(float)

    change = close.diff()
    gains = change.clip(lower=0.0).rolling(MONTH).sum()
    moves = change.abs().rolling(MONTH).sum()
    rsi = (gains / moves).where(moves != 0.0, 0.5)

    relative = (close / close.shift(HALF_YEAR) - 1.0) - (spy / spy.shift(HALF_YEAR) - 1.0)
    spy_return = np.log(spy / spy.shift(MONTH))

    columns = [
        variance, tlt_return, term_spread, default_spread, dollar, oil,
        ma_signal, momentum, rsi, relative, spy_return,
    ]
    return np.column_stack([c.to_numpy(dtype=float) for c in columns])


def _forecast(x: np.ndarray, y: np.ndarray, u: int) -> float | None:
    """One-factor three-pass regression filter forecast made at session u.

    Returns None if there are too few training observations.
    """
    sample = np.arange(u - MONTH, YEAR - 1, -TRAIN_STEP)
    if len(sample) < MIN_OBS:
        return None
    x_train = x[sample]
    y_train = y[sample]
    y_mean = float(y_train.mean())
    dy = y_train - y_mean

    keep = np.ptp(x_train, axis=0) > TOL
    if not keep.any() or float(dy @ dy) <= TOL:
        return y_mean
    x_train = x_train[:, keep]
    mean = x_train.mean(axis=0)
    std = x_train.std(axis=0, ddof=1)
    z = (x_train - mean) / std
    z_now = (x[u, keep] - mean) / std

    # Pass 1: time-series slope of each predictor on the target.
    phi = (z - z.mean(axis=0)).T @ dy / float(dy @ dy)
    dphi = phi - phi.mean()
    if float(dphi @ dphi) <= TOL:
        return y_mean

    # Pass 2: cross-sectional slope of each session's predictors on phi.
    factor = z @ dphi / float(dphi @ dphi)
    factor_now = float(z_now @ dphi / float(dphi @ dphi))

    # Pass 3: predictive regression of the target on the factor.
    df = factor - factor.mean()
    if float(df @ df) <= TOL:
        return y_mean
    slope = float(df @ dy) / float(df @ df)
    intercept = y_mean - slope * float(factor.mean())
    return intercept + slope * factor_now


class Strategy(BaseStrategy):
    universe = SECTORS + SIGNAL_ONLY
    rebalance = "M"
    lookback = MAX_ROWS

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        n = len(prices)
        if n < MIN_ROWS:
            return {}
        t = n - 1
        yields = prices[YIELDS].ffill()
        bill = yields["^IRX"].to_numpy(dtype=float)

        views = np.zeros(len(SECTORS))
        omega = np.zeros(len(SECTORS))
        for i, sector in enumerate(SECTORS):
            x = _predictors(prices, yields, sector)
            if not np.isfinite(x[YEAR:]).all() or not np.isfinite(bill[YEAR:]).all():
                return {}
            close = prices[sector].to_numpy(dtype=float)
            target = np.full(n, np.nan)
            target[:-MONTH] = close[MONTH:] / close[:-MONTH] - 1.0 - bill[:-MONTH] / 100.0 / 12.0

            view = _forecast(x, target, t)
            if view is None:
                return {}
            views[i] = view

            squared_errors = []
            for k in range(1, ERROR_MONTHS + 1):
                u = t - MONTH * k
                past = _forecast(x, target, u)
                if past is None:
                    return {}
                squared_errors.append((past - target[u]) ** 2)
            omega[i] = max(float(np.mean(squared_errors)), OMEGA_FLOOR)

        daily = prices[SECTORS].pct_change().iloc[-COV_WINDOW:].to_numpy(dtype=float)
        sigma = np.cov(daily, rowvar=False, ddof=1) * MONTH

        w_ref = np.full(len(SECTORS), 1.0 / len(SECTORS))
        implied = RISK_AVERSION * sigma @ w_ref
        prior_precision = np.linalg.pinv(TAU * sigma)
        view_precision = np.diag(1.0 / omega)
        posterior_cov = np.linalg.pinv(prior_precision + view_precision)
        mu = posterior_cov @ (prior_precision @ implied + view_precision @ views)
        sigma_bl = sigma + posterior_cov
        w = np.linalg.pinv(RISK_AVERSION * sigma_bl) @ mu

        if not np.isfinite(w).all():
            return {}
        gross = float(np.abs(w).sum())
        if gross > MAX_GROSS:
            # The tiny factor keeps rounding from pushing gross above the limit.
            w = w * (MAX_GROSS / gross) * (1.0 - 1e-12)
        return {sector: float(w[i]) for i, sector in enumerate(SECTORS)}
