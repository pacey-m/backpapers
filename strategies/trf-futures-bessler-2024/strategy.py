"""Target-factor return forecasts with Black-Litterman weights across futures.

Paper: Bessler, W. and Wolff, D. (2024), "Portfolio Optimization with Sector
Return Prediction Models", Journal of Risk and Financial Management 17, 254.
doi:10.3390/jrfm17060254

Rules (meta.json "rules"):
1. Decide at the last session of each month. The nine markets are ES=F, ZN=F,
   CL=F, GC=F, HG=F, ZC=F, ZS=F, 6E=F and 6J=F. Use all the daily history
   provided. A 'month' below means 21 sessions, and returns are simple returns
   of the back-adjusted prices.
2. For each market i and any session s with at least 252 earlier sessions,
   compute its own predictors: (a) 1 if the price at s is at or above the
   average of the 12 prices at s, s-21, ..., s-231, else 0; (b) 1 if the price
   at s is at or above the price at s-252, else 0; (c) the sum of positive daily
   returns over the last 21 sessions divided by the sum of absolute daily
   returns over those sessions (0.5 if the denominator is zero); (d) the
   market's 126-session return minus the equal-weighted average 126-session
   return of the nine markets; (e) the market's 21-session return; (f) the sum
   of its squared daily returns over the last 21 sessions.
3. Add five predictors shared by all markets, each a 21-session return at s:
   ES=F (stock market), ZN=F (government bonds), the average of 6E=F and 6J=F
   (dollar weakness), CL=F (oil) and HG=F (industrial activity). Each market
   therefore has 11 predictors.
4. The target y(s) is the market's return from session s to session s+21.
5. Forecast function for market i as of session e: the training observations are
   s = e-21, e-26, e-31, ... (every 5th session going back) while s has at least
   252 earlier sessions, so every target is already known at e. Standardise each
   predictor with its training mean and standard deviation, apply the same
   numbers to its value at e, and drop predictors whose training standard
   deviation is zero.
6. Three-pass regression filter with one factor, using the target as its own
   proxy. Pass 1: for each predictor j, regress its standardised training values
   on y (with intercept) and keep the slope phi_j. Pass 2: for each training
   session and for e, regress the cross-section of the standardised predictor
   values on the phi_j (with intercept); the slope is the factor value F. Pass 3:
   regress y on F over the training sessions (with intercept). The forecast is
   the intercept plus the slope times F at e. If the phi_j have no dispersion or
   F has no variance, the forecast is the training mean of y.
7. The current forecast Q_i is the forecast function at the decision session T.
8. Forecast reliability: for k = 1 to 12, run the forecast function as of
   e = T-21k (using only data up to e) and compare it with the realised return
   from e to e+21. Keep only the k for which there are at least 24 training
   observations. Omega_i is the mean of the squared errors. If fewer than 6
   values of k qualify, hold no positions.
9. Sigma is the sample covariance matrix of the nine markets' daily returns over
   the last 504 sessions (or all available if fewer), multiplied by 21.
10. Black-Litterman: the reference weights are 1/9 per market, implied returns
    are Pi = 5 x Sigma x reference weights, tau = 0.1, the view matrix is the
    identity and Omega is the diagonal matrix of the Omega_i. Let
    A = inverse(inverse(tau x Sigma) + inverse(Omega)). The combined mean is
    mu = A x (inverse(tau x Sigma) x Pi + inverse(Omega) x Q), and the combined
    covariance is Sigma + A.
11. Weights are w = inverse(Sigma + A) x mu / 5, unconstrained, so positions may
    be long or short and need not sum to 1. If the sum of absolute weights
    exceeds 2, scale all weights down proportionally so that it equals 2. Hold
    until the next month-end.

Implementation notes
* lookback = 700 sessions. Sessions are indexed 0..T within the window and T is
  the decision session, so "at least 252 earlier sessions" means s >= 252.
* Isolated missing prices are forward-filled. Rows before every market has a
  price are dropped; if the remaining history is too short, nothing is held.
* Standard deviations use ddof=1. A standard deviation, phi dispersion or factor
  variance below 1e-12 counts as zero.
* If any Omega_i is zero or not finite, nothing is held that month.
* The gross cap is applied a hair below 2 so that floating-point rounding cannot
  push the sum of absolute weights above the limit.
* The engine's forced initial decision is not a month-end; the same calculation
  is run there.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKETS = ["ES=F", "ZN=F", "CL=F", "GC=F", "HG=F", "ZC=F", "ZS=F", "6E=F", "6J=F"]
MONTH = 21
MIN_HISTORY = 252          # earlier sessions needed to compute predictors
TREND_POINTS = 12
RELATIVE_WINDOW = 126
TRAIN_STEP = 5
ERROR_MONTHS = 12
MIN_TRAIN_OBS = 24
MIN_ERRORS = 6
COV_WINDOW = 504
RISK_AVERSION = 5.0
TAU = 0.1
MAX_GROSS = 2.0
TINY = 1e-12


def _predictors(price: np.ndarray, ret: np.ndarray) -> np.ndarray:
    """Array (sessions x markets x 11); NaN for sessions with too little history."""
    n_rows, n_markets = price.shape
    idx = np.arange(MIN_HISTORY, n_rows)
    now = price[idx]

    trend_avg = price[idx[:, None] - MONTH * np.arange(TREND_POINTS)].mean(axis=1)
    above_avg = (now >= trend_avg).astype(float)
    above_year = (now >= price[idx - MIN_HISTORY]).astype(float)

    window = ret[idx[:, None] - np.arange(MONTH)]  # (sessions, 21, markets)
    up = np.clip(window, 0.0, None).sum(axis=1)
    total = np.abs(window).sum(axis=1)
    up_share = np.divide(up, total, out=np.full_like(up, 0.5), where=total > 0.0)

    half_year = now / price[idx - RELATIVE_WINDOW] - 1.0
    relative = half_year - half_year.mean(axis=1, keepdims=True)
    month_ret = now / price[idx - MONTH] - 1.0
    squared = (window ** 2).sum(axis=1)

    own = np.stack([above_avg, above_year, up_share, relative, month_ret, squared], axis=2)

    col = {t: j for j, t in enumerate(MARKETS)}
    shared = np.column_stack([
        month_ret[:, col["ES=F"]],
        month_ret[:, col["ZN=F"]],
        (month_ret[:, col["6E=F"]] + month_ret[:, col["6J=F"]]) / 2.0,
        month_ret[:, col["CL=F"]],
        month_ret[:, col["HG=F"]],
    ])
    shared = np.repeat(shared[:, None, :], n_markets, axis=1)

    result = np.full((n_rows, n_markets, own.shape[2] + shared.shape[2]), np.nan)
    result[idx] = np.concatenate([own, shared], axis=2)
    return result


def _training_sessions(e: int) -> np.ndarray:
    """s = e-21, e-26, ... while s >= 252."""
    return np.arange(e - MONTH, MIN_HISTORY - 1, -TRAIN_STEP)


def _forecast(x: np.ndarray, price: np.ndarray, e: int) -> float:
    """One-factor three-pass regression filter forecast for one market as of e."""
    s = _training_sessions(e)
    y = price[s + MONTH] / price[s] - 1.0
    y_mean = float(y.mean())
    y_dev = y - y_mean

    train = x[s]
    mean = train.mean(axis=0)
    std = train.std(axis=0, ddof=1)
    keep = std > TINY
    syy = float(y_dev @ y_dev)
    if int(keep.sum()) < 2 or syy < TINY:
        return y_mean

    z = (train[:, keep] - mean[keep]) / std[keep]
    z_now = (x[e, keep] - mean[keep]) / std[keep]

    # Pass 1: slope of each predictor on the target.
    phi = (y_dev @ z) / syy
    # Pass 2: cross-sectional slope on phi gives the factor.
    phi_dev = phi - phi.mean()
    dispersion = float(phi_dev @ phi_dev)
    if dispersion < TINY:
        return y_mean
    factor = (z @ phi_dev) / dispersion
    factor_now = float(z_now @ phi_dev) / dispersion
    # Pass 3: target on factor.
    if float(np.var(factor)) < TINY:
        return y_mean
    factor_dev = factor - factor.mean()
    slope = float(factor_dev @ y_dev) / float(factor_dev @ factor_dev)
    return y_mean + slope * (factor_now - float(factor.mean()))


class Strategy(BaseStrategy):
    universe = ["ES=F", "ZN=F", "CL=F", "GC=F", "HG=F", "ZC=F", "ZS=F", "6E=F", "6J=F"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in MARKETS}
        price = prices[MARKETS].ffill().dropna().to_numpy(dtype=float)
        last = len(price) - 1

        # Past decision points with enough training data to measure errors.
        past = [
            last - MONTH * k
            for k in range(1, ERROR_MONTHS + 1)
            if len(_training_sessions(last - MONTH * k)) >= MIN_TRAIN_OBS
        ]
        if len(past) < MIN_ERRORS:
            return flat

        ret = np.zeros_like(price)
        ret[1:] = price[1:] / price[:-1] - 1.0
        x = _predictors(price, ret)

        n = len(MARKETS)
        q = np.zeros(n)
        omega = np.zeros(n)
        for i in range(n):
            series = price[:, i]
            q[i] = _forecast(x[:, i, :], series, last)
            errors = [
                series[e + MONTH] / series[e] - 1.0 - _forecast(x[:, i, :], series, e)
                for e in past
            ]
            omega[i] = float(np.mean(np.square(errors)))

        if not (np.isfinite(q).all() and np.isfinite(omega).all() and (omega > 0.0).all()):
            return flat

        sigma = np.cov(ret[1:][-COV_WINDOW:], rowvar=False, ddof=1) * MONTH
        if not np.isfinite(sigma).all():
            return flat

        # Black-Litterman with an identity view matrix.
        reference = np.full(n, 1.0 / n)
        pi = RISK_AVERSION * sigma @ reference
        prior_precision = np.linalg.pinv(TAU * sigma)
        view_precision = np.diag(1.0 / omega)
        a = np.linalg.pinv(prior_precision + view_precision)
        mu = a @ (prior_precision @ pi + view_precision @ q)
        w = np.linalg.pinv(sigma + a) @ mu / RISK_AVERSION

        if not np.isfinite(w).all():
            return flat
        gross = float(np.abs(w).sum())
        if gross > MAX_GROSS:
            w = w * (MAX_GROSS / gross * (1.0 - 1e-12))
        return {t: float(w[i]) for i, t in enumerate(MARKETS)}
