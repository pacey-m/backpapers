"""Commodity futures volatility target with a 210-day trend floor.

Paper: Soberón, G. (2026), "Protecting an S&P 500 Investment in the Currency You
Spend: Out-of-Sample Tests of Volatility, Trend and Local-Rate Rules across 31
Currencies", Zenodo (working paper). doi:10.5281/zenodo.25406056
Applying the paper's equity rule to commodity futures is our extension.

Rules (meta.json "rules"):
1. Trade nine commodity futures (CL=F, NG=F, GC=F, SI=F, HG=F, ZC=F, ZS=F, ZW=F,
   LE=F). Each has its own slice of 1/9 of NAV, and the authors' equity rule
   below runs unchanged and separately on each (our choice of markets and equal
   slices; the paper tests no commodity market).
2. The review happens on the first trading session of each calendar month, using
   closes up to and including that day. The function runs daily and returns
   'no change' on every other day. Orders execute at the next session's close.
3. At each review, for each future, fit a GARCH(1,1) with a constant mean and
   normal innovations by maximum likelihood to its most recent daily simple
   returns in percent: up to 1,000 returns, or as many as the history window
   holds (at least 250, our choice).
4. Sum the GARCH forecast variances for the next 21 sessions. The annualised
   volatility forecast is sqrt(sum) / 100 * sqrt(252 / 21). If the fit fails or
   does not converge, use instead the sample standard deviation of the same
   returns (as fractions) times sqrt(252).
5. The new target exposure of a future is 0.15 divided by its volatility
   forecast, clipped to the range 0.30 to 1.00.
6. If the future's close on the review day is below the simple average of its
   last 210 daily closes (review day included), the new target is 0.30 whatever
   the volatility forecast says.
7. A future's exposure changes to the new target only if the two differ by at
   least 0.20 in absolute terms; otherwise the previous target exposure is kept
   until the next review. Before the first review the exposure of every future is
   1.00. The comparison is with the previous target, not with the drifted weight.
8. The weight of each future is its exposure times 1/9, always long, so each is
   between 3.3% and 11.1% of NAV in notional terms. There is no Treasury refuge:
   the rest is left uninvested. The rule is never fully out of the market.
9. Trade only on a review where at least one future's exposure changes (or at the
   very first review); then set all nine weights to their current exposure times
   1/9. Otherwise return 'no change' and let the weights drift.

Implementation notes
* The first review is the first first-of-month session with nothing held.
  Positions are never closed afterwards.
* No state is kept between calls. The previous target exposures are recovered
  from ctx.holdings by undoing the price drift since the last trade. That trade
  executed one session after some earlier review. For each such session the
  exposures are backed out, and the session chosen is the one where all of them
  lie in [0.30, 1.00] and the most sit exactly on a bound (ties: the latest).
  Trading and roll costs make the recovered values differ very slightly from the
  targets, so values close to a bound are snapped to it.
* lookback = 700 sessions, so the GARCH fit uses up to 699 returns.
* The GARCH likelihood is maximised with a deterministic Nelder-Mead search
  (run twice, the second time from the first result). The variance recursion
  starts from an exponentially weighted backcast, as in the arch package.
  Constraints (omega > 0, alpha >= 0, beta >= 0, alpha + beta < 1) are imposed
  by transforming the parameters.
* A market with fewer than 250 returns keeps its previous exposure.
"""
from __future__ import annotations

import math
from typing import Callable

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKERS = ["CL=F", "NG=F", "GC=F", "SI=F", "HG=F", "ZC=F", "ZS=F", "ZW=F", "LE=F"]
SLICE = 1.0 / 9.0
MAX_RETURNS = 1000
MIN_RETURNS = 250
HORIZON = 21
ANNUAL_DAYS = 252
TARGET_VOL = 0.15
MIN_EXPOSURE = 0.30
MAX_EXPOSURE = 1.00
SMA_DAYS = 210
BAND = 0.20
START_EXPOSURE = 1.00
SNAP_TOL = 0.005
NM_MAX_ITER = 2000
NM_F_TOL = 1e-7
NM_X_TOL = 1e-4


def _logistic(x: float) -> float:
    return 1.0 / (1.0 + math.exp(-min(max(x, -30.0), 30.0)))


def _params(theta: np.ndarray) -> tuple[float, float, float, float]:
    """(mu, omega, alpha, beta) from the unconstrained search vector."""
    mu = float(theta[0])
    omega = math.exp(min(max(float(theta[1]), -30.0), 20.0))
    persistence = _logistic(float(theta[2]))
    alpha = persistence * _logistic(float(theta[3]))
    return mu, omega, alpha, persistence - alpha


def _variances(
    resid: np.ndarray, omega: float, alpha: float, beta: float, backcast: float
) -> np.ndarray:
    """Conditional variances s_t = omega + alpha * e_{t-1}^2 + beta * s_{t-1}."""
    s = np.empty(len(resid))
    s[0] = omega + (alpha + beta) * backcast
    s[1:] = omega + alpha * resid[:-1] ** 2
    step, power = 1, beta
    while step < len(s):
        s[step:] += power * s[:-step]
        step *= 2
        power *= power
    return s


def _nelder_mead(
    f: Callable[[np.ndarray], float], start: np.ndarray, steps: np.ndarray
) -> tuple[np.ndarray, bool]:
    """Minimise f; returns (best point, converged)."""
    points = np.vstack([start, start + np.diag(steps)])
    values = np.array([f(p) for p in points])
    for _ in range(NM_MAX_ITER):
        order = np.argsort(values, kind="stable")
        points, values = points[order], values[order]
        if values[-1] - values[0] <= NM_F_TOL and np.abs(points[1:] - points[0]).max() <= NM_X_TOL:
            return points[0], True
        centroid = points[:-1].mean(axis=0)
        reflected = centroid + (centroid - points[-1])
        f_reflected = f(reflected)
        if f_reflected < values[0]:
            expanded = centroid + 2.0 * (centroid - points[-1])
            f_expanded = f(expanded)
            if f_expanded < f_reflected:
                points[-1], values[-1] = expanded, f_expanded
            else:
                points[-1], values[-1] = reflected, f_reflected
        elif f_reflected < values[-2]:
            points[-1], values[-1] = reflected, f_reflected
        else:
            towards = reflected if f_reflected < values[-1] else points[-1]
            contracted = centroid + 0.5 * (towards - centroid)
            f_contracted = f(contracted)
            if f_contracted < min(f_reflected, values[-1]):
                points[-1], values[-1] = contracted, f_contracted
            else:
                points[1:] = points[0] + 0.5 * (points[1:] - points[0])
                values[1:] = [f(p) for p in points[1:]]
    best = int(np.argmin(values))
    return points[best], False


def _garch_vol(returns: np.ndarray) -> float | None:
    """Annualised 21-session GARCH(1,1) volatility forecast, or None if the fit fails."""
    mean = float(returns.mean())
    variance = float(returns.var())
    if not math.isfinite(variance) or variance <= 0.0:
        return None
    tau = min(75, len(returns))
    decay = 0.94 ** np.arange(tau)
    backcast = float(np.sum(decay * (returns[:tau] - mean) ** 2) / decay.sum())

    def neg_loglik(theta: np.ndarray) -> float:
        mu, omega, alpha, beta = _params(theta)
        resid = returns - mu
        s = _variances(resid, omega, alpha, beta, backcast)
        value = 0.5 * float(np.sum(np.log(s) + resid ** 2 / s))
        return value if math.isfinite(value) else 1e300

    start = np.array([mean, math.log(0.05 * variance), math.log(0.95 / 0.05), math.log(0.05 / 0.90)])
    first, _ = _nelder_mead(neg_loglik, start, np.array([0.1 * math.sqrt(variance), 0.5, 0.5, 0.5]))
    best, converged = _nelder_mead(
        neg_loglik, first, np.array([0.05 * math.sqrt(variance), 0.25, 0.25, 0.25])
    )
    if not converged:
        return None

    mu, omega, alpha, beta = _params(best)
    resid = returns - mu
    s = _variances(resid, omega, alpha, beta, backcast)
    step_var = omega + alpha * float(resid[-1]) ** 2 + beta * float(s[-1])
    total = step_var
    for _ in range(HORIZON - 1):
        step_var = omega + (alpha + beta) * step_var
        total += step_var
    if not math.isfinite(total) or total <= 0.0:
        return None
    return math.sqrt(total) / 100.0 * math.sqrt(ANNUAL_DAYS / HORIZON)


def _new_target(close: pd.Series) -> float | None:
    """New target exposure of one future, or None if its history is too short."""
    returns = close.pct_change().dropna().to_numpy(dtype=float)[-MAX_RETURNS:]
    if len(returns) < MIN_RETURNS:
        return None
    if close.iloc[-1] < close.iloc[-SMA_DAYS:].mean():
        return MIN_EXPOSURE
    vol = _garch_vol(100.0 * returns)
    if vol is None:
        vol = float(returns.std(ddof=1)) * math.sqrt(ANNUAL_DAYS)
    if vol <= 0.0:
        return MAX_EXPOSURE
    return min(max(TARGET_VOL / vol, MIN_EXPOSURE), MAX_EXPOSURE)


def _previous_targets(prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
    """Target exposures set at the last trade, recovered from the drifted holdings."""
    filled = prices[TICKERS].ffill()
    held = np.array([t in ctx.holdings for t in TICKERS])
    weights = np.array([float(ctx.holdings.get(t, 0.0)) for t in TICKERS])
    first_entry = min(ctx.entry_date.values())
    months = filled.index.to_period("M")
    now = filled.iloc[-1].to_numpy(dtype=float)

    best = np.where(held, weights / SLICE, START_EXPOSURE)
    best_score = (False, -1)
    for review in range(1, len(filled) - 1):
        executed = review + 1
        if months[review] == months[review - 1] or filled.index[executed] < first_entry:
            continue
        ratio = now / filled.iloc[executed].to_numpy(dtype=float)
        ratio = np.where(np.isfinite(ratio) & (ratio > 0.0), ratio, 1.0)
        remainder = 1.0 - float(np.sum(weights * (1.0 - 1.0 / ratio)))
        if remainder <= 0.0:
            continue
        exposure = np.where(held, weights / ratio / remainder / SLICE, START_EXPOSURE)
        feasible = bool(
            np.all((exposure >= MIN_EXPOSURE - SNAP_TOL) & (exposure <= MAX_EXPOSURE + SNAP_TOL))
        )
        on_bound = (np.abs(exposure - MIN_EXPOSURE) <= SNAP_TOL) | (
            np.abs(exposure - MAX_EXPOSURE) <= SNAP_TOL
        )
        score = (feasible, int(on_bound.sum()))
        if score >= best_score:
            best, best_score = exposure, score

    best = np.clip(best, MIN_EXPOSURE, MAX_EXPOSURE)
    best = np.where(np.abs(best - MIN_EXPOSURE) <= SNAP_TOL, MIN_EXPOSURE, best)
    best = np.where(np.abs(best - MAX_EXPOSURE) <= SNAP_TOL, MAX_EXPOSURE, best)
    return {t: float(e) for t, e in zip(TICKERS, best)}


class Strategy(BaseStrategy):
    universe = ["CL=F", "NG=F", "GC=F", "SI=F", "HG=F", "ZC=F", "ZS=F", "ZW=F", "LE=F"]
    rebalance = "D"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if ctx.session_of_month != 1:
            return None

        first_review = not ctx.holdings
        if first_review:
            exposure = {t: START_EXPOSURE for t in TICKERS}
        else:
            exposure = _previous_targets(prices, ctx)

        changed = False
        for ticker in TICKERS:
            target = _new_target(prices[ticker].dropna())
            if target is not None and abs(target - exposure[ticker]) >= BAND - 1e-9:
                exposure[ticker] = target
                changed = True

        if not (changed or first_review):
            return None
        return {t: float(exposure[t] * SLICE) for t in TICKERS}
