"""Walk-forward ARIMA next-day forecast, long-short S&P 500 (SPY).

Paper: Kashif, K. and Slepaczuk, R. (2024), "LSTM-ARIMA as a Hybrid Approach in
Algorithmic Investment Strategies", arXiv:2406.18206.

Rules (meta.json "rules"):
1. Trade SPY only, long-short: once the first model has been estimated, the
   position is always +100% or -100% of NAV.
2. Decide every session one minute before the close (15:59 US Eastern), so the
   order fills at the close. The price at the decision time is used as that
   day's close (our choice); earlier sessions use their closing prices.
3. Walk forward without anchoring: estimate on a window of 1250 consecutive daily
   closes, keep the chosen model fixed for the following 250 sessions, then move
   the window forward by 250 sessions and estimate again. The first window is the
   first 1250 sessions of available data, and no position is taken before it is
   complete.
4. In each window, consider ARIMA(p,1,q) models of the closing price with a
   constant, for every p from 0 to 6 and q from 0 to 6 (49 models), and keep the
   one with the lowest Akaike information criterion.
5. Estimate each model on first differences of the price by conditional Gaussian
   maximum likelihood (conditional sum of squares), using the same observations
   for all orders (the first 6 differences only serve as lags).
   AIC = -2 ln L + 2k, with k = p + q + 2 (constant and error variance). Fits
   that are not stationary or not invertible are discarded (our choice).
6. On each session t of the 250-session block, keep the order and coefficients
   fixed, update the model's residuals with all closes up to t, and forecast the
   close of t+1 one step ahead: the close of t plus the forecast price change.
7. If the forecast close for t+1 is above the close of t, hold SPY at +100%; if
   it is below, hold -100%. If they are exactly equal, keep the previous position
   (our choice).

Implementation notes
* The first session of available data is taken to be 2016-01-04. Sessions are
  numbered from it with the NYSE holiday calendar built below, so the blocks do
  not depend on when the function is called. Block k = (n - 1250) // 250 is
  estimated on sessions 250k+1 to 250k+1250, where n is today's number. The
  decision at n = 1250 uses today's 15:59 price as the window's last point.
* A session's close is its last 1-minute bar; today's is the last completed bar.
* A block needs up to 1499 sessions of history, so lookback is 1500 sessions of
  1-minute bars. The engine therefore starts reporting about a year after the
  first model could have traded.
* Nothing is cached: the block's 49 models are re-estimated at every decision,
  from the block's closes only, so the result is the same on every day of it.
* Estimation is Levenberg-Marquardt from Hannan-Rissanen starting values (pure
  AR models are exact least squares), with residuals before the sample set to 0.
  All models are fitted in one batch; the MA filter is applied by FFT. Trial
  steps far outside the invertible region are refused, and a fit that ends
  non-invertible or non-stationary is discarded.
* AIC ties go to the smaller p+q, then the smaller p.
* The target is sent every session, which keeps a short position at -100%.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "SPY"
FIT_CLOSES = 1250
BLOCK = 250
MAX_ORDER = 6
N_PARAMS = 1 + 2 * MAX_ORDER     # constant, phi 1..6, theta 1..6
BARS_PER_SESSION = 390
FIRST_SESSION = np.datetime64("2016-01-04")

LONG_AR = 20                     # Hannan-Rissanen first-stage order
START_MODULUS = 0.95
MAX_TRIAL_MODULUS = 1.005
MAX_ITERATIONS = 25
TOLERANCE = 1e-7                 # relative fall in the sum of squares
FFT_SIZE = 2560                  # at least twice the estimation sample (1243)

# (p, q), ordered so that the first minimum of the AIC wins ties
ORDERS = sorted(
    [(p, q) for p in range(MAX_ORDER + 1) for q in range(MAX_ORDER + 1)],
    key=lambda order: (order[0] + order[1], order[0]),
)
P = np.array([p for p, _ in ORDERS])
Q = np.array([q for _, q in ORDERS])
LAGS = np.arange(1, MAX_ORDER + 1)
MASK = np.column_stack([np.ones(len(ORDERS)), LAGS <= P[:, None], LAGS <= Q[:, None]]).astype(float)


def _nyse_holidays(first_year: int, last_year: int) -> np.ndarray:
    """Full-day NYSE closures."""
    days = [pd.Timestamp("2018-12-05"), pd.Timestamp("2025-01-09")]  # national days of mourning
    one = pd.Timedelta(days=1)

    def nth_weekday(year: int, month: int, weekday: int, n: int) -> pd.Timestamp:
        first = pd.Timestamp(year=year, month=month, day=1)
        return first + one * ((weekday - first.day_of_week) % 7 + 7 * (n - 1))

    def observed(day: pd.Timestamp) -> pd.Timestamp:
        if day.day_of_week == 5:
            return day - one
        if day.day_of_week == 6:
            return day + one
        return day

    for year in range(first_year, last_year + 1):
        # Easter Sunday (Gregorian computus)
        a = year % 19
        b, c = divmod(year, 100)
        d, e = divmod(b, 4)
        g = (b - (b + 8) // 25 + 1) // 3
        h = (19 * a + b - d - g + 15) % 30
        i, k = divmod(c, 4)
        el = (32 + 2 * e + 2 * i - h - k) % 7
        m = (a + 11 * h + 22 * el) // 451
        month, day = divmod(h + el - 7 * m + 114, 31)
        easter = pd.Timestamp(year=year, month=month, day=day + 1)

        new_year = pd.Timestamp(year=year, month=1, day=1)
        if new_year.day_of_week != 5:  # not observed when it falls on a Saturday
            days.append(observed(new_year))
        may_end = pd.Timestamp(year=year, month=5, day=31)
        days += [
            nth_weekday(year, 1, 0, 3),                           # Martin Luther King Jr. Day
            nth_weekday(year, 2, 0, 3),                           # Washington's Birthday
            easter - 2 * one,                                     # Good Friday
            may_end - one * may_end.day_of_week,                  # Memorial Day
            observed(pd.Timestamp(year=year, month=7, day=4)),
            nth_weekday(year, 9, 0, 1),                           # Labor Day
            nth_weekday(year, 11, 3, 4),                          # Thanksgiving
            observed(pd.Timestamp(year=year, month=12, day=25)),
        ]
        if year >= 2022:
            days.append(observed(pd.Timestamp(year=year, month=6, day=19)))
    return np.sort(np.array([day.to_datetime64() for day in days]).astype("datetime64[D]"))


HOLIDAYS = _nyse_holidays(2016, 2045)


def _lag_rows(series: np.ndarray, first: int, order: int) -> list[np.ndarray]:
    """Lags 1..order of ``series`` for the observations from ``first`` on."""
    return [series[first - i:len(series) - i] for i in range(1, order + 1)]


def _companion(top: np.ndarray) -> np.ndarray:
    matrices = np.zeros((len(top), MAX_ORDER, MAX_ORDER))
    matrices[:, 0, :] = top
    matrices[:, 1:, :-1] = np.eye(MAX_ORDER - 1)
    return matrices


def _max_modulus(top: np.ndarray) -> np.ndarray:
    """Largest companion root: phi for the AR part, -theta for the MA part."""
    return np.abs(np.linalg.eigvals(_companion(top))).max(axis=1)


def _inverse_ma(theta: np.ndarray, length: int) -> np.ndarray:
    """Impulse response of 1 / theta(B), one row per model, by repeated doubling."""
    power = _companion(-theta)
    states = np.zeros((len(theta), MAX_ORDER, 1))
    states[:, 0, 0] = 1.0
    while states.shape[2] < length:
        states = np.concatenate([states, power @ states], axis=2)
        power = power @ power
    return states[:, 0, :length]


def _evaluate(beta: np.ndarray, mask: np.ndarray, base_fft: np.ndarray,
              n: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """J'J, J'e and the sum of squared residuals for each model."""
    h_fft = np.fft.rfft(_inverse_ma(beta[:, 1 + MAX_ORDER:], n), FFT_SIZE)
    filtered = np.fft.irfft(h_fft[:, None, :] * base_fft[None, :, :], FFT_SIZE)[:, :, :n]
    regressors = filtered[:, :1 + MAX_ORDER]
    resid = filtered[:, -1] - np.einsum("mk,mkt->mt", beta[:, :1 + MAX_ORDER], regressors)
    twice = np.fft.irfft(h_fft * np.fft.rfft(resid, FFT_SIZE), FFT_SIZE)[:, :n]
    jac = np.zeros((len(beta), N_PARAMS, n))
    jac[:, :1 + MAX_ORDER] = -regressors
    for j in range(1, MAX_ORDER + 1):
        jac[:, MAX_ORDER + j, j:] = -twice[:, :-j]
    jac *= mask[:, :, None]
    normal = jac @ jac.transpose(0, 2, 1)
    grad = (jac @ resid[:, :, None])[:, :, 0]
    return normal, grad, (resid ** 2).sum(axis=1)


def _masked_solve(gram: np.ndarray, rhs: np.ndarray, mask: np.ndarray) -> np.ndarray:
    """Least squares for every model at once; unused coefficients are 0."""
    system = gram * mask[:, :, None] * mask[:, None, :] + (1.0 - mask)[:, :, None] * np.eye(mask.shape[1])
    return np.linalg.solve(system, (rhs * mask)[:, :, None])[:, :, 0]


def _start_values(diffs: np.ndarray, base: np.ndarray) -> np.ndarray:
    # Hannan-Rissanen: a long autoregression for residuals, then least squares
    long_x = np.vstack([np.ones(len(diffs) - LONG_AR), *_lag_rows(diffs, LONG_AR, LONG_AR)])
    long_coef = np.linalg.lstsq(long_x.T, diffs[LONG_AR:], rcond=None)[0]
    resid = np.zeros(len(diffs))
    resid[LONG_AR:] = diffs[LONG_AR:] - long_coef @ long_x
    first = LONG_AR + MAX_ORDER
    design = np.vstack([
        np.ones(len(diffs) - first),
        *_lag_rows(diffs, first, MAX_ORDER),
        *_lag_rows(resid, first, MAX_ORDER),
    ])
    beta = _masked_solve(design @ design.T, design @ diffs[first:], MASK)

    modulus = _max_modulus(-beta[:, 1 + MAX_ORDER:])
    shrink = np.minimum(1.0, START_MODULUS / np.maximum(modulus, 1e-12))
    beta[:, 1 + MAX_ORDER:] *= shrink[:, None] ** LAGS

    # Pure AR models: exact conditional least squares on the common sample
    x, y = base[:1 + MAX_ORDER], base[-1]
    pure = Q == 0
    beta[pure] = 0.0
    beta[pure, :1 + MAX_ORDER] = _masked_solve(x @ x.T, x @ y, MASK[pure, :1 + MAX_ORDER])
    return beta


def _select_model(diffs: np.ndarray) -> np.ndarray:
    """Coefficients (constant, phi, theta) of the lowest-AIC ARMA of the differences."""
    n = len(diffs) - MAX_ORDER
    base = np.vstack([np.ones(n), *_lag_rows(diffs, MAX_ORDER, MAX_ORDER), diffs[MAX_ORDER:]])
    base_fft = np.fft.rfft(base, FFT_SIZE)
    beta = _start_values(diffs, base)
    normal, grad, sse = _evaluate(beta, MASK, base_fft, n)

    active = np.flatnonzero(Q > 0)
    damping = np.full(len(ORDERS), 1e-3)
    for _ in range(MAX_ITERATIONS):
        if active.size == 0:
            break
        mask = MASK[active]
        diag = np.einsum("mii->mi", normal[active])
        ridge = damping[active, None] * diag + (1.0 - mask)
        system = normal[active] + ridge[:, :, None] * np.eye(N_PARAMS)
        step = np.linalg.solve(system, -grad[active, :, None])[:, :, 0]
        trial = beta[active] + step
        allowed = _max_modulus(-trial[:, 1 + MAX_ORDER:]) < MAX_TRIAL_MODULUS
        trial = np.where(allowed[:, None], trial, beta[active])
        new_normal, new_grad, new_sse = _evaluate(trial, mask, base_fft, n)

        better = allowed & (new_sse < sse[active])
        converged = better & (sse[active] - new_sse < TOLERANCE * sse[active])
        rows = active[better]
        beta[rows] = trial[better]
        normal[rows] = new_normal[better]
        grad[rows] = new_grad[better]
        sse[rows] = new_sse[better]
        damping[active] = np.where(better, np.maximum(damping[active] / 10.0, 1e-6), damping[active] * 10.0)
        active = active[~(converged | (damping[active] > 1e8))]

    aic = n * (np.log(2.0 * math.pi * sse / n) + 1.0) + 2.0 * (P + Q + 2)
    valid = (
        (_max_modulus(beta[:, 1:1 + MAX_ORDER]) < 1.0)
        & (_max_modulus(-beta[:, 1 + MAX_ORDER:]) < 1.0)
        & np.isfinite(aic)
    )
    return beta[int(np.argmin(np.where(valid, aic, np.inf)))]


def _forecast_change(diffs: np.ndarray, beta: np.ndarray) -> float:
    """One-step forecast of the next price change with fixed coefficients."""
    const = beta[0]
    phi = beta[1:1 + MAX_ORDER]
    theta = beta[1 + MAX_ORDER:]
    resid = np.zeros(len(diffs))
    for t in range(MAX_ORDER, len(diffs)):
        past_diffs = diffs[t - MAX_ORDER:t][::-1]
        past_resid = resid[t - MAX_ORDER:t][::-1]
        resid[t] = diffs[t] - const - phi @ past_diffs - theta @ past_resid
    return float(const + phi @ diffs[-MAX_ORDER:][::-1] + theta @ resid[-MAX_ORDER:][::-1])


class Strategy(BaseStrategy):
    universe = ["SPY"]
    rebalance = "I"
    decision_times = ["close-1"]
    bar = "1Min"
    fields = ["close"]
    lookback = (FIT_CLOSES + BLOCK) * BARS_PER_SESSION

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        values = prices[TICKER].to_numpy(dtype=float)
        # Regular-hours bars fall on the same date in Eastern time and in UTC
        days = prices.index.values.astype("datetime64[D]")
        priced = np.isfinite(values)
        values, days = values[priced], days[priced]
        if values.size == 0:
            return None

        today = days[-1]
        number = int(np.busday_count(FIRST_SESSION, today + np.timedelta64(1, "D"), holidays=HOLIDAYS))
        if number < FIT_CLOSES:
            return None
        offset = (number - FIT_CLOSES) // BLOCK * BLOCK
        start = np.busday_offset(FIRST_SESSION, offset, holidays=HOLIDAYS)
        end = np.busday_offset(FIRST_SESSION, offset + FIT_CLOSES - 1, holidays=HOLIDAYS)
        if days[0] > start:
            return None  # the window does not reach the start of the estimation block

        last_bar = np.flatnonzero(np.append(days[1:] != days[:-1], True))
        dates, closes = days[last_bar], values[last_bar]
        first = int(np.searchsorted(dates, start))
        dates, closes = dates[first:], closes[first:]
        fit_count = int(np.searchsorted(dates, end, side="right"))

        diffs = np.diff(closes)
        beta = _select_model(diffs[:fit_count - 1])
        change = _forecast_change(diffs, beta)

        if change > 0.0:
            return {TICKER: 1.0}
        if change < 0.0:
            return {TICKER: -1.0}
        return None
