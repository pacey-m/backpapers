"""Volatility timing with a GARCH-Jump-MIDAS forecast.

Paper: Pan, Z., Bu, R., Liu, L. and Wang, Y. (2020), "Macroeconomic
fundamentals, jump dynamics and expected volatility", Quantitative Finance.
doi:10.1080/14697688.2020.1736317

Rules (meta.json "rules"):
1. Each session t, use the available history (up to about 700 sessions). Daily
   log return r = ln(SPY close / previous SPY close). Term spread = ^TNX close
   minus ^IRX close, in percentage points, with missing values forward-filled.
2. Estimation data end at the last session of the calendar month before the
   month of t. Drop the first, possibly partial, calendar month of the window.
   For each complete month m, v_m is the mean of squared daily log returns in
   that month and S_m is the term spread at its last session.
3. Long-run (MIDAS) component: use 12 monthly lags with weights phi_k
   proportional to (1 - k/13)^4 for k = 1..12, normalised to sum to 1. Define
   X1_m = sum of phi_k * ln(v_{m-k}) and X2_m = sum of phi_k * S_{m-k}.
4. Fit ln(v_m) = c + a * X1_m + b * X2_m by ordinary least squares over all
   complete months that have 12 earlier complete months (at least 12
   observations are required, otherwise hold no position). The raw long-run
   variance of a month, including the month of t, is exp(c + a*X1 + b*X2),
   computed only from earlier months. Every day in a month takes that month's
   value.
5. Let mu be the mean daily log return over the estimation days that have a
   long-run value, and e = r - mu. Multiply the raw long-run variance by the
   average of e^2 / raw variance over those days. The result is tau, so that
   e^2 / tau averages 1 on the estimation days.
6. Short-run component: g_t = (1 - alpha - beta) + alpha * e_{t-1}^2 / tau_{t-1}
   + beta * g_{t-1}, starting at g = 1 on the first day that has tau.
7. Jumps: a daily Poisson number of jumps n with intensity lambda, each of mean
   zero and variance kappa * tau_t. The diffusive variance is
   (1 - lambda*kappa) * tau_t * g_t. The density of e_t is the sum over
   n = 0..3 of the Poisson probability of n times a zero-mean normal density
   with variance (1 - lambda*kappa) * tau_t * g_t + n * kappa * tau_t.
8. Choose alpha, beta, lambda and kappa by maximising the sum of log densities
   over the estimation days on a fixed grid: alpha in {0.02, 0.05, 0.08, 0.11,
   0.14, 0.17, 0.20}; beta in {0.70, 0.75, 0.80, 0.84, 0.87, 0.90, 0.93};
   lambda in {0.02, 0.05, 0.10}; kappa in {2, 4, 8}. Keep only combinations
   with alpha + beta < 0.995.
9. Keep the fitted parameters, mu and the scaling constant fixed, and run the g
   recursion forward through day t. The forecast daily variance for the next
   session is h = tau * ((1 - lambda*kappa) * g_{t+1} + lambda*kappa), where
   tau is the value for the month of t.
10. Expected excess return: the mean over the whole available window of SPY's
    daily simple return minus the previous session's ^IRX / 100 / 252.
11. SPY weight = expected daily excess return / (3 * h), where 3 is the risk
    aversion. Clip the weight to the range 0 to 1.5. The rest stays in cash, or
    is borrowed if the weight is above 1. Trade to the new weight every session.
12. The position is long-only and is expected to be in the market almost all
    the time. It goes to zero only if the trailing mean excess return is
    negative.

Implementation notes
* ^TNX and ^IRX (quoted in percent) are signals only and are never held.
* The month of t is always treated as current, even if t is its last session.
* The model is refitted from the window on every call (no state is kept).
* The Poisson sum is truncated at n = 3 and not renormalised.
* Likelihood ties go to the first combination in (alpha, beta, lambda, kappa)
  grid order.
* v_m and the densities are floored at tiny positive values to avoid log(0).
* A non-finite forecast or input to the fit is treated as "no position".
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

N_LAGS = 12
MIN_OBS = 12
ALPHAS = (0.02, 0.05, 0.08, 0.11, 0.14, 0.17, 0.20)
BETAS = (0.70, 0.75, 0.80, 0.84, 0.87, 0.90, 0.93)
LAMBDAS = (0.02, 0.05, 0.10)
KAPPAS = (2.0, 4.0, 8.0)
MAX_PERSISTENCE = 0.995
MAX_JUMPS = 3
RISK_AVERSION = 3.0
MAX_WEIGHT = 1.5
TINY_VARIANCE = 1e-12
TINY_DENSITY = 1e-300


class Strategy(BaseStrategy):
    universe = ["SPY", "^TNX", "^IRX"]
    rebalance = "D"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {"SPY": 0.0}
        spy = prices["SPY"]
        tnx = prices["^TNX"].ffill()
        irx = prices["^IRX"].ffill()

        variance = self._forecast_variance(spy, tnx - irx)
        if variance is None:
            return flat

        excess = spy / spy.shift(1) - 1.0 - irx.shift(1) / 100.0 / 252.0
        expected = float(excess.mean())
        weight = expected / (RISK_AVERSION * variance)
        if not math.isfinite(weight):
            return flat
        return {"SPY": float(min(max(weight, 0.0), MAX_WEIGHT))}

    def _forecast_variance(self, spy: pd.Series, spread: pd.Series) -> float | None:
        """Next-session variance forecast h, or None if it cannot be estimated."""
        close = spy.to_numpy(dtype=float)
        returns = np.full(len(close), np.nan)
        returns[1:] = np.log(close[1:] / close[:-1])

        # Month codes: 0 is the dropped first month, the last one is the month of t.
        month_key = np.asarray(spy.index.year) * 12 + np.asarray(spy.index.month)
        _, codes = np.unique(month_key, return_inverse=True)
        counts = np.bincount(codes)
        n_months = len(counts)
        n_complete = n_months - 2
        if n_complete - N_LAGS < MIN_OBS:
            return None

        month_var = (np.bincount(codes, weights=returns ** 2) / counts)[1:-1]
        month_spread = spread.to_numpy(dtype=float)[np.cumsum(counts) - 1][1:-1]
        log_var = np.log(np.maximum(month_var, TINY_VARIANCE))
        if not (np.isfinite(log_var).all() and np.isfinite(month_spread).all()):
            return None

        # MIDAS regressors for complete months 12..n_complete (the last is the month of t).
        phi = (1.0 - np.arange(1, N_LAGS + 1) / (N_LAGS + 1)) ** 4
        phi = phi / phi.sum()
        targets = range(N_LAGS, n_complete + 1)
        x1 = np.array([phi @ log_var[i - N_LAGS:i][::-1] for i in targets])
        x2 = np.array([phi @ month_spread[i - N_LAGS:i][::-1] for i in targets])
        design = np.column_stack([np.ones(len(x1)), x1, x2])
        coef = np.linalg.lstsq(design[:-1], log_var[N_LAGS:], rcond=None)[0]
        raw_month = np.exp(design @ coef)

        # Daily series from the first day that has a long-run value through day t.
        first_code = N_LAGS + 1
        has_long_run = codes >= first_code
        day_codes = codes[has_long_run]
        day_returns = returns[has_long_run]
        raw_day = raw_month[day_codes - first_code]
        n_est = int((day_codes < n_months - 1).sum())

        mu = float(day_returns[:n_est].mean())
        e = day_returns - mu
        scale = float((e[:n_est] ** 2 / raw_day[:n_est]).mean())
        tau = raw_day * scale
        if not (np.isfinite(tau).all() and (tau > 0.0).all()):
            return None

        # GARCH recursion for every (alpha, beta) pair at once.
        pairs = [(a, b) for a in ALPHAS for b in BETAS if a + b < MAX_PERSISTENCE]
        alpha = np.array([p[0] for p in pairs])
        beta = np.array([p[1] for p in pairs])
        omega = 1.0 - alpha - beta
        shock = e ** 2 / tau
        g = np.empty((len(e) + 1, len(pairs)))
        g[0] = 1.0
        for j in range(len(e)):
            g[j + 1] = omega + alpha * shock[j] + beta * g[j]

        # Jump mixture likelihood: days x (alpha, beta) x (lambda, kappa).
        jumps = [(lam, kap) for lam in LAMBDAS for kap in KAPPAS]
        lam = np.array([q[0] for q in jumps])
        kap = np.array([q[1] for q in jumps])
        tau_est = tau[:n_est]
        diffusive = (1.0 - lam * kap) * (tau_est[:, None] * g[:n_est])[:, :, None]
        e_sq = (e[:n_est] ** 2)[:, None, None]
        density = np.zeros_like(diffusive)
        for n in range(MAX_JUMPS + 1):
            prob = np.exp(-lam) * lam ** n / math.factorial(n)
            var = diffusive + n * kap * tau_est[:, None, None]
            density += prob * np.exp(-0.5 * e_sq / var) / np.sqrt(2.0 * math.pi * var)
        loglik = np.log(np.maximum(density, TINY_DENSITY)).sum(axis=0)

        # Row-major argmax picks the first combination in grid order on ties.
        best_pair, best_jump = divmod(int(np.argmax(loglik)), len(jumps))
        jump_share = float(lam[best_jump] * kap[best_jump])
        g_next = float(g[-1, best_pair])
        h = float(tau[-1]) * ((1.0 - jump_share) * g_next + jump_share)
        if not math.isfinite(h) or h <= 0.0:
            return None
        return h
