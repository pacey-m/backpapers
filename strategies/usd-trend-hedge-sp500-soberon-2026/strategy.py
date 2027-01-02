"""S&P 500 protection in the spending currency: volatility target and trend filter.

Paper: Soberón, G. (2026), "Protecting an S&P 500 Investment in the Currency You
Spend: Out-of-Sample Tests of Volatility, Trend and Local-Rate Rules across 31
Currencies", Zenodo (working paper). doi:10.5281/zenodo.25406056

Rules (meta.json "rules"):
1. Run one independent slice of 1/8 of NAV for each home currency: MXN (6M=F),
   EUR (6E=F), JPY (6J=F), GBP (6B=F), CHF (6S=F), CAD (6C=F), AUD (6A=F) and
   NZD (6N=F). The equal split across home currencies is our choice.
2. For each home currency, build the daily return of the S&P 500 in that currency
   as (1 + ES=F return) / (1 + currency future return - y/252) - 1. Here y is that
   currency future's annualised roll yield on the decision date, applied to the
   whole window, so that the bracket approximates the spot exchange-rate move (our
   choice of proxy). Compound these returns into an index.
3. Act only on the first trading session of each month (on all other days return
   no change). For each slice, fit a GARCH(1,1) with constant mean and normal
   errors by maximum likelihood to the last 1,000 daily returns of its
   local-currency index, or to all available if fewer (at most about 700 here).
   Sum the 21 daily variance forecasts and annualise: sigma = sqrt(sum x 252/21).
   If the fit fails, use the sample standard deviation of the same returns times
   sqrt(252).
4. The slice's target equity exposure is 0.15 / sigma, limited to 0.30 to 1.00.
5. If the slice's local-currency index on the review day is below its 210-session
   simple moving average (the review day included), set the target to 0.30
   regardless of volatility.
6. Change the slice's exposure only if the new target differs from its current
   target exposure by at least 0.20; otherwise keep the current one. The band is
   measured against the previous target, not against the drifted weight.
7. Before the first review every slice's exposure is taken to be 1.00, and the
   band is applied against that value.
8. With exposure e_c in slice c, hold ES=F at the sum of e_c / 8 over the eight
   slices and each currency future c at -e_c / 8. The rest of the slice sits in
   local cash, which needs no position. Exposure is never below 30%.
9. Trade only when at least one slice's target exposure changes (and at the first
   review); between those dates leave the positions to drift by returning no change.

Implementation notes
* The first review is the first first-of-month session with no position held.
* No state is kept between calls, so the previous targets (rules 6 and 7) are
  recovered from the drifted holdings. Every trade sets all nine positions at once,
  executes on the second session of a month, and has ES=F notional equal to the
  total currency notional. The last trade date is therefore the second session at
  whose prices the current positions net to (closest to) zero. Unwinding the price
  drift from that date gives the targets; the NAV change since then is
  1 / (1 - net current weight). Trading and roll costs are ignored in this step,
  so recovered targets can differ very slightly from the ones originally set.
  They are limited to 0.30 to 1.00, the range every target lies in.
* If the last trade is older than the price window, the recovery is approximate.
* lookback = 701 sessions gives at most 700 daily returns.
* A missing roll yield is taken as 0.
* The GARCH fit uses returns x 100, starts the variance at the sample variance,
  and uses a deterministic Nelder-Mead search with omega > 0, alpha and beta >= 0
  and alpha + beta < 1. A fit "fails" if the search does not converge or the
  forecast is not a finite positive number.
* The trend filter is off while fewer than 210 index values are available.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

EQUITY = "ES=F"
CURRENCIES = ["6M=F", "6E=F", "6J=F", "6B=F", "6S=F", "6C=F", "6A=F", "6N=F"]
SLICES = 8
FIT_RETURNS = 1000
HORIZON = 21
DAYS_PER_YEAR = 252.0
TARGET_VOL = 0.15
MIN_EXPOSURE = 0.30
MAX_EXPOSURE = 1.00
INITIAL_EXPOSURE = 1.00
SMA_SESSIONS = 210
BAND = 0.20
BAND_TOL = 1e-9

# GARCH optimiser settings (returns are in percent)
STARTS = [(0.05, 0.90), (0.10, 0.80), (0.15, 0.70), (0.05, 0.60)]
MAX_ITER = 2000
F_TOL = 1e-7
X_TOL = 1e-4


def _logistic(x: float) -> float:
    return 1.0 / (1.0 + math.exp(-min(max(x, -30.0), 30.0)))


def _logit(p: float) -> float:
    return math.log(p / (1.0 - p))


def _params(theta: np.ndarray) -> tuple[float, float, float, float]:
    """Map unconstrained values to (mu, omega, alpha, beta)."""
    mu = float(theta[0])
    omega = math.exp(min(max(float(theta[1]), -30.0), 30.0))
    persistence = _logistic(float(theta[2]))
    share = _logistic(float(theta[3]))
    return mu, omega, persistence * share, persistence * (1.0 - share)


def _variances(e2: np.ndarray, omega: float, alpha: float, beta: float,
               start: float) -> np.ndarray:
    """h[0] = start; h[t] = omega + alpha * e2[t-1] + beta * h[t-1]."""
    n = len(e2)
    shocks = np.empty(n)
    shocks[0] = start
    shocks[1:] = omega + alpha * e2[:-1]
    return np.convolve(shocks, beta ** np.arange(n))[:n]


def _neg_loglik(theta: np.ndarray, r: np.ndarray, start: float) -> float:
    mu, omega, alpha, beta = _params(theta)
    e2 = (r - mu) ** 2
    h = _variances(e2, omega, alpha, beta, start)
    value = float(0.5 * np.sum(np.log(h) + e2 / h))
    return value if math.isfinite(value) else math.inf


def _nelder_mead(r: np.ndarray, start_var: float, origin: np.ndarray,
                 step: np.ndarray) -> tuple[np.ndarray, float, bool]:
    """Minimise the negative log-likelihood; returns (point, value, converged)."""
    size = len(origin)
    points = [origin] + [origin + step * np.eye(size)[i] for i in range(size)]
    values = [_neg_loglik(p, r, start_var) for p in points]
    for _ in range(MAX_ITER):
        order = np.argsort(values, kind="stable")
        points = [points[i] for i in order]
        values = [values[i] for i in order]
        spread = max(float(np.max(np.abs(p - points[0]))) for p in points[1:])
        if values[-1] - values[0] <= F_TOL and spread <= X_TOL:
            return points[0], values[0], True
        centroid = np.mean(points[:-1], axis=0)
        reflected = 2.0 * centroid - points[-1]
        f_reflected = _neg_loglik(reflected, r, start_var)
        if f_reflected < values[0]:
            expanded = 3.0 * centroid - 2.0 * points[-1]
            f_expanded = _neg_loglik(expanded, r, start_var)
            if f_expanded < f_reflected:
                points[-1], values[-1] = expanded, f_expanded
            else:
                points[-1], values[-1] = reflected, f_reflected
        elif f_reflected < values[-2]:
            points[-1], values[-1] = reflected, f_reflected
        else:
            towards = reflected if f_reflected < values[-1] else points[-1]
            contracted = centroid + 0.5 * (towards - centroid)
            f_contracted = _neg_loglik(contracted, r, start_var)
            if f_contracted < min(f_reflected, values[-1]):
                points[-1], values[-1] = contracted, f_contracted
            else:
                points = [points[0]] + [points[0] + 0.5 * (p - points[0]) for p in points[1:]]
                values = [values[0]] + [_neg_loglik(p, r, start_var) for p in points[1:]]
    best = int(np.argmin(values))
    return points[best], values[best], False


def _garch_vol(returns: np.ndarray) -> float | None:
    """Annualised 21-session GARCH(1,1) volatility forecast, or None if the fit fails."""
    r = returns * 100.0
    start_var = float(np.var(r))
    if not start_var > 0.0:
        return None
    mean = float(np.mean(r))
    origins = [
        np.array([mean, math.log(start_var * (1.0 - a - b)), _logit(a + b), _logit(a / (a + b))])
        for a, b in STARTS
    ]
    origin = min(origins, key=lambda p: _neg_loglik(p, r, start_var))
    step = np.array([0.1 * math.sqrt(start_var), 0.5, 0.5, 0.5])
    first, _, _ = _nelder_mead(r, start_var, origin, step)
    # restart from the first solution to guard against a collapsed simplex
    theta, value, converged = _nelder_mead(r, start_var, first, step)
    if not converged or not math.isfinite(value):
        return None
    mu, omega, alpha, beta = _params(theta)
    e2 = (r - mu) ** 2
    h = _variances(e2, omega, alpha, beta, start_var)
    forecast = omega + alpha * float(e2[-1]) + beta * float(h[-1])
    total = 0.0
    for _ in range(HORIZON):
        total += forecast
        forecast = omega + (alpha + beta) * forecast
    if not (math.isfinite(total) and total > 0.0):
        return None
    return math.sqrt(total * DAYS_PER_YEAR / HORIZON) / 100.0


class Strategy(BaseStrategy):
    universe = ["ES=F", "6M=F", "6E=F", "6J=F", "6B=F", "6S=F", "6C=F", "6A=F", "6N=F"]
    rebalance = "D"
    lookback = 701

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if ctx.session_of_month != 1:
            return None

        first_review = not ctx.holdings
        current = self._previous_targets(prices, ctx)
        targets: dict[str, float] = {}
        changed = False
        for currency in CURRENCIES:
            new = self._new_target(prices, ctx, currency)
            old = current[currency]
            if new is not None and abs(new - old) >= BAND - BAND_TOL:
                targets[currency] = new
                changed = True
            else:
                targets[currency] = old

        if not (first_review or changed):
            return None

        out = {currency: -targets[currency] / SLICES for currency in CURRENCIES}
        out[EQUITY] = sum(targets[currency] / SLICES for currency in CURRENCIES)
        return out

    def _previous_targets(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        """Each slice's last target exposure, recovered from the drifted holdings."""
        if not ctx.holdings:
            return {currency: INITIAL_EXPOSURE for currency in CURRENCIES}

        held = pd.Series({t: float(ctx.holdings.get(t, 0.0)) for t in self.universe})
        px = prices[self.universe]
        month = px.index.to_period("M")
        second = pd.Series(1, index=px.index).groupby(month).cumsum() == 2
        dates = px.index[second.to_numpy()]
        dates = dates[dates < ctx.date]
        opened = ctx.entry_date.get(EQUITY)
        if opened is not None:
            dates = dates[dates >= opened]

        unwound = held
        growth = 1.0
        if len(dates) > 0:
            # current positions valued at each candidate trade date's prices
            valued = px.loc[dates] / px.iloc[-1] * held
            residual = valued.sum(axis=1).abs() / valued.abs().sum(axis=1)
            residual = residual.dropna()
            net = float(held.sum())
            if len(residual) > 0 and net < 1.0:
                unwound = valued.loc[residual.idxmin()]
                growth = 1.0 / (1.0 - net)

        targets: dict[str, float] = {}
        for currency in CURRENCIES:
            if currency not in ctx.holdings:
                targets[currency] = INITIAL_EXPOSURE
                continue
            exposure = -float(unwound[currency]) * growth * SLICES
            targets[currency] = min(max(exposure, MIN_EXPOSURE), MAX_EXPOSURE)
        return targets

    def _new_target(self, prices: pd.DataFrame, ctx: Context, currency: str) -> float | None:
        """This review's target for one slice, before the band (None if no data)."""
        daily = prices[[EQUITY, currency]].pct_change().dropna()
        roll_yield = float(ctx.carry.get(currency, 0.0))
        if not math.isfinite(roll_yield):
            roll_yield = 0.0
        spot_move = daily[currency] - roll_yield / DAYS_PER_YEAR
        local = ((1.0 + daily[EQUITY]) / (1.0 + spot_move) - 1.0).to_numpy()
        if len(local) < 2:
            return None

        index = np.concatenate(([1.0], np.cumprod(1.0 + local)))
        if len(index) >= SMA_SESSIONS and index[-1] < np.mean(index[-SMA_SESSIONS:]):
            return MIN_EXPOSURE

        sample = local[-FIT_RETURNS:]
        sigma = _garch_vol(sample)
        if sigma is None:
            sigma = float(np.std(sample, ddof=1)) * math.sqrt(DAYS_PER_YEAR)
        if not sigma > 0.0:
            return MAX_EXPOSURE
        return float(min(max(TARGET_VOL / sigma, MIN_EXPOSURE), MAX_EXPOSURE))
