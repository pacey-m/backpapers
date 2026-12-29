"""Country equity volatility target and trend filter with a monthly Treasury refuge (v7m).

Paper: Soberón, G. (2026), "Protecting an S&P 500 Investment in the Currency You
Spend: Out-of-Sample Tests of Volatility, Trend and Local-Rate Rules across 31
Currencies", Zenodo (working paper). doi:10.5281/zenodo.25406056

Rules (meta.json "rules"):
1. The portfolio has 15 equal sleeves of 1/15 of NAV, one for each of EWK, EWO,
   EPOL, THD, EIDO, EPHE, ENZL, EIRL, EDEN, EFNL, GREK, EPU, ARGT, VNM and NORW.
   The rule runs separately in each sleeve. The equal-weight combination of the
   sleeves is our choice.
2. Decisions are made only at the close of the first trading session of each
   calendar month (the review day). On every other session nothing changes.
3. For each ETF, on the review day, fit a GARCH(1,1) with a constant mean and
   normal innovations by maximum likelihood to its most recent daily returns up
   to and including that day: at most 1,000, or as many as the price window holds
   (our choice forced by the engine). Sum the forecast variances for the next 21
   days and annualise: sigma = sqrt(sum) * sqrt(252/21). If the fit fails or does
   not converge, use the sample standard deviation of the same returns times
   sqrt(252).
4. The ETF's raw target equity exposure is 0.15 / sigma, clipped to the range
   0.30 to 1.00.
5. If the ETF's close on the review day is below its 210-day simple moving
   average (the last 210 daily closes including that day), the new target is 0.30
   regardless of volatility.
6. The sleeve moves to the new target only if it differs from its previous target
   exposure by at least 0.20 in absolute terms; otherwise it keeps the previous
   target. The comparison is with the previous target, not the drifted weight.
   Before the first decision the exposure is 1.00. The equity share never goes
   below 0.30, so the rule is never fully out of equities.
7. On the same review day only, check IEF: if its close is above its own 210-day
   simple moving average, each sleeve's non-equity part (1 minus its equity
   exposure) is held in IEF until the next review; otherwise it is held in T-bills
   through BIL. The refuge weight is the sum over sleeves of (1 - exposure)/15,
   placed entirely in IEF or entirely in BIL, and the other of the two gets 0.
8. Trade only when the rule changes a target: if no sleeve's equity exposure
   changes and the IEF signal is the same as at the previous review, return no
   change and let holdings drift. Otherwise set every country ETF to exposure/15,
   and IEF and BIL to their weights from the previous rule (resetting all sleeves
   together is our choice).
9. A decision taken at the review day's close is executed by the engine at the
   next session's close. The portfolio is long only, with no leverage.

Implementation notes
* A review day is a row whose month differs from the previous row's month.
* The previous target and IEF signal are rebuilt on each call: start at exposure
  1.00, replay the last 12 earlier reviews in the window, then apply the latest
  one. Each past review uses only data up to its own date. Because the window
  starts later relative to a past review, its GARCH fit sees fewer returns than
  it did when it was current, so a replayed target can differ from the one set
  at the time.
* If the portfolio holds nothing (the engine's first call, which need not be a
  review day), the targets of the latest review are set even if unchanged.
* GARCH: returns are scaled by 100 for the fit. The likelihood is maximised with
  a damped Fisher-scoring iteration from a fixed start (mu = sample mean,
  alpha = 0.05, beta = 0.90, omega = 0.05 * variance), with omega > 0,
  alpha >= 0, beta >= 0 and alpha + beta < 1. The variance recursion starts from
  an exponentially weighted backcast, as in the arch package.
* When the trend filter sets the new target to 0.30, the volatility forecast
  cannot matter, so no model is fitted.
* An ETF with fewer than 250 returns or fewer than 210 closes at a review has its
  whole sleeve in the refuge (exposure 0). This is only a data guard and is not
  expected from 2018.
* Isolated missing closes are forward-filled.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

COUNTRIES = [
    "EWK", "EWO", "EPOL", "THD", "EIDO", "EPHE", "ENZL", "EIRL",
    "EDEN", "EFNL", "GREK", "EPU", "ARGT", "VNM", "NORW",
]
BOND = "IEF"
BILLS = "BIL"

TARGET_VOL = 0.15
MIN_EXPOSURE = 0.30
MAX_EXPOSURE = 1.00
BAND = 0.20
SMA_DAYS = 210
MAX_FIT_RETURNS = 1000
MIN_FIT_RETURNS = 250
HORIZON = 21
REPLAY_REVIEWS = 12
TOLERANCE = 1e-9

SCALE = 100.0
MAX_PERSISTENCE = 0.99999
MAX_ITERATIONS = 200
LOGLIK_TOL = 1e-7


def _linear_filter(x: np.ndarray, beta: float) -> np.ndarray:
    """y[:, t] = x[:, t] + beta * y[:, t - 1], computed by repeated doubling."""
    y = x.copy()
    step = 1
    coef = beta
    while step < y.shape[1]:
        y[:, step:] += coef * y[:, :-step]
        coef *= coef
        step *= 2
    return y


def _loglik(theta: np.ndarray, y: np.ndarray, backcast: float) -> tuple[float, tuple]:
    """Gaussian GARCH(1,1) log-likelihood (without the constant) and its state."""
    mu, log_omega, b, c = (float(v) for v in theta)
    omega = math.exp(log_omega)
    persistence = MAX_PERSISTENCE / (1.0 + math.exp(-b))
    share = 1.0 / (1.0 + math.exp(-c))
    alpha = persistence * share
    beta = persistence - alpha
    e = y - mu
    lagged_sq = np.concatenate(([backcast], e[:-1] ** 2))
    x = omega + alpha * lagged_sq
    x[0] += beta * backcast
    s = _linear_filter(x[None, :], beta)[0]
    value = -0.5 * float(np.sum(np.log(s) + e * e / s))
    return value, (omega, alpha, beta, persistence, share, e, lagged_sq, s)


def _score_and_information(state: tuple, backcast: float) -> tuple[np.ndarray, np.ndarray]:
    """Gradient and expected information in the unconstrained parameters."""
    omega, alpha, beta, persistence, share, e, lagged_sq, s = state
    d_mu = np.concatenate(([0.0], -2.0 * alpha * e[:-1]))
    lagged_var = np.concatenate(([backcast], s[:-1]))
    inputs = np.vstack([d_mu, np.ones_like(s), lagged_sq, lagged_var])
    rel = _linear_filter(inputs, beta) / s

    gradient = 0.5 * (rel @ (e * e / s - 1.0))
    gradient[0] += float(np.sum(e / s))
    information = 0.5 * (rel @ rel.T)
    information[0, 0] += float(np.sum(1.0 / s))

    d_persistence = persistence * (1.0 - persistence / MAX_PERSISTENCE)
    d_share = share * (1.0 - share)
    jacobian = np.array([
        [1.0, 0.0, 0.0, 0.0],
        [0.0, omega, 0.0, 0.0],
        [0.0, 0.0, d_persistence * share, persistence * d_share],
        [0.0, 0.0, d_persistence * (1.0 - share), -persistence * d_share],
    ])
    return jacobian.T @ gradient, jacobian.T @ information @ jacobian


def _garch_variance_sum(y: np.ndarray) -> float | None:
    """Sum of the next HORIZON forecast variances; None if the fit does not converge."""
    mean = float(y.mean())
    variance = float(y.var())
    if not variance > 0.0:
        return None
    head = (y[:75] - mean) ** 2
    decay = 0.94 ** np.arange(len(head))
    backcast = float(np.sum(decay * head) / np.sum(decay))

    start_persistence = 0.95 / MAX_PERSISTENCE
    start_share = 0.05 / 0.95
    theta = np.array([
        mean,
        math.log(0.05 * variance),
        math.log(start_persistence / (1.0 - start_persistence)),
        math.log(start_share / (1.0 - start_share)),
    ])
    spread = 10.0 * math.sqrt(variance)
    lower = np.array([mean - spread, -30.0, -20.0, -20.0])
    upper = np.array([mean + spread, 20.0, 20.0, 20.0])

    value, state = _loglik(theta, y, backcast)
    gradient, information = _score_and_information(state, backcast)
    damping = 1e-2
    converged = False
    for _ in range(MAX_ITERATIONS):
        damped = information + damping * np.diag(np.diag(information) + 1e-3)
        step = np.linalg.solve(damped, gradient)
        trial = np.clip(theta + step, lower, upper)
        trial_value, trial_state = _loglik(trial, y, backcast)
        if math.isfinite(trial_value) and trial_value > value:
            gain = trial_value - value
            theta, value, state = trial, trial_value, trial_state
            if gain < LOGLIK_TOL and damping <= 1.0:
                converged = True
                break
            damping = max(damping / 10.0, 1e-6)
            gradient, information = _score_and_information(state, backcast)
        else:
            damping *= 10.0
            if damping > 1e10:
                # No step improves the likelihood: a stationary point.
                converged = True
                break
    if not converged:
        return None

    omega, alpha, beta, _, _, e, _, s = state
    forecast = omega + alpha * float(e[-1]) ** 2 + beta * float(s[-1])
    total = forecast
    for _ in range(HORIZON - 1):
        forecast = omega + (alpha + beta) * forecast
        total += forecast
    return total


def _forecast_vol(returns: np.ndarray) -> float:
    """Annualised GARCH volatility forecast, or the sample volatility if the fit fails."""
    total = _garch_variance_sum(SCALE * returns)
    if total is not None and math.isfinite(total) and total > 0.0:
        return math.sqrt(total) / SCALE * math.sqrt(252.0 / HORIZON)
    return float(np.std(returns, ddof=1)) * math.sqrt(252.0)


def _review_exposure(close: np.ndarray, previous: float) -> float:
    """Target equity exposure of one sleeve at a review; ``close`` ends on that day."""
    close = close[~np.isnan(close)]
    if len(close) < max(MIN_FIT_RETURNS + 1, SMA_DAYS):
        return 0.0
    if close[-1] < close[-SMA_DAYS:].mean():
        target = MIN_EXPOSURE
    else:
        returns = (close[1:] / close[:-1] - 1.0)[-MAX_FIT_RETURNS:]
        sigma = _forecast_vol(returns)
        if sigma > 0.0:
            target = min(max(TARGET_VOL / sigma, MIN_EXPOSURE), MAX_EXPOSURE)
        else:
            target = MAX_EXPOSURE
    if abs(target - previous) >= BAND - TOLERANCE:
        return float(target)
    return previous


def _above_sma(close: np.ndarray) -> bool:
    """True if the last close is above its SMA_DAYS average."""
    close = close[~np.isnan(close)]
    if len(close) < SMA_DAYS:
        return False
    return bool(close[-1] > close[-SMA_DAYS:].mean())


class Strategy(BaseStrategy):
    universe = COUNTRIES + [BOND, BILLS]
    rebalance = "D"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        months = np.asarray(prices.index.month)
        reviews = np.flatnonzero(months[1:] != months[:-1]) + 1
        if len(reviews) == 0:
            return None
        is_review = int(reviews[-1]) == len(prices) - 1
        invested = len(ctx.holdings) > 0
        if not is_review and invested:
            return None

        filled = prices.ffill()
        closes = {t: filled[t].to_numpy(dtype=float) for t in COUNTRIES + [BOND]}

        exposure = {t: MAX_EXPOSURE for t in COUNTRIES}
        bond_up = False
        previous_exposure = dict(exposure)
        previous_bond_up = bond_up
        for position in reviews[-(REPLAY_REVIEWS + 1):]:
            end = int(position) + 1
            previous_exposure = dict(exposure)
            previous_bond_up = bond_up
            for t in COUNTRIES:
                exposure[t] = _review_exposure(closes[t][:end], exposure[t])
            bond_up = _above_sma(closes[BOND][:end])

        if invested:
            unchanged = bond_up == previous_bond_up and all(
                abs(exposure[t] - previous_exposure[t]) < TOLERANCE for t in COUNTRIES
            )
            if unchanged:
                return None

        sleeve = 1.0 / len(COUNTRIES)
        target = {t: float(exposure[t] * sleeve) for t in COUNTRIES}
        refuge = float(sum((1.0 - exposure[t]) * sleeve for t in COUNTRIES))
        target[BOND] = refuge if bond_up else 0.0
        target[BILLS] = 0.0 if bond_up else refuge
        return target
