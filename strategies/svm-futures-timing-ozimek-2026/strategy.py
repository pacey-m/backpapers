"""Polynomial SVM indicator timing on cross-asset futures.

Paper: Ozimek, K. (2026), "Regime-conditional Distributional Comparison of
Trading Strategies: A GAMLSS/ZAGA Framework Applied to the S&P 500", SSRN.
doi:10.2139/ssrn.7058418 (arXiv:2606.31251)

Rules (meta.json "rules"):
1. Trade ZN=F, GC=F, CL=F, 6E=F and ZC=F (our choice of markets; the paper uses
   the S&P 500). Fit a separate model for each market, using only its own daily
   closes. Each market has an equal slice of 20% of NAV in notional (our choice).
2. Indicator 1: the close minus its 15-session simple moving average, current
   close included.
3. Indicator 2: the MACD line (12-session EMA of closes minus 26-session EMA, in
   price units) minus its signal line (9-session EMA of the MACD line). EMAs use
   alpha = 2/(n+1) and are seeded with the simple average of the first n values
   (our choice).
4. Indicators 3 to 5: stochastic oscillator from closes only. Fast %K =
   (close - lowest close of the last 14 sessions) / (highest close - lowest close
   of those 14). Fast %D = 3-session simple average of fast %K. Slow %D =
   3-session simple average of fast %D (simple averages and closes-only high and
   low are our choice).
5. Indicators 6 and 7: the 14-session RSI with Wilder smoothing (our choice of
   smoothing), and 14-session Williams %R = (highest close - close) /
   (highest close - lowest close) over 14 sessions, from closes only.
6. Lag the inputs by one session: the model's target is the daily log return of
   session t, ln(P_t / P_{t-1}), and its inputs are the seven indicators at the
   close of session t-1. Where P_t or P_{t-1} is zero or negative, the log return
   does not exist; leave that observation out of the training set and keep the
   rest (our choice).
7. Walk forward in non-overlapping blocks of 40 sessions. For each block, train
   once on the 160 sessions immediately before the block's first session (target
   returns of those 160 sessions, each paired with the previous session's
   indicators). Keep that model for all 40 sessions of the block. A block starts
   on the first NYSE session of 2018, and the other blocks are counted from it in
   both directions (our choice of anchor).
8. Rescale each indicator to [-1, 1] as 2*(x - min)/(max - min) - 1, with min and
   max taken over that block's training inputs. Apply the same values, without
   clipping (our choice), to the block's later inputs.
9. Fit an epsilon-support vector regression with kernel k(u, v) = (2 + u.v/7)^2.
   Cost C = 1 and epsilon = 0.1. Before fitting, standardise each rescaled input
   and the target to zero mean and unit sample standard deviation using the
   training window, and convert predictions back to log-return units (these
   settings are the defaults of the R package the author uses; our choice, as the
   paper does not state them).
10. For each block, compute the model's fitted values on its training
    observations and take their 40th and 60th percentiles, q40 and q60 (linear
    interpolation, our choice).
11. At each daily close, predict the next session's log return from the
    indicators at that close, using the model of the block that the next session
    belongs to. The signal is +1 if the prediction is above q60, -1 if it is below
    q40, and 0 otherwise.
12. Each market's target weight is 0.20 times its signal. Rebalance daily, so
    gross exposure is at most 100% of NAV and unused slices are flat.

Implementation notes
* Blocks are counted on the NYSE calendar (weekdays minus exchange holidays and
  one-off closures), not from the start of the price window, which slides.
* No model is cached. The block's model is refitted on each decision date from
  the same data, so it is the same model for the whole block.
* Indicators are computed on a slice that starts 250 sessions before the block's
  first training input, so the EMA and Wilder recursions do not depend on where
  the price window starts.
* The kernel has an exact finite feature map (35 terms; its constant is absorbed
  by the SVR intercept). The SVR is solved in that space with a deterministic
  primal-dual interior-point method in numpy.
* "Training inputs" are those of the observations kept under rule 6.
* Neutral values: %K and %R are 0.5 when the 14-session range is zero, RSI is 50
  when there are no gains or losses, and a constant input is rescaled to 0.
* A market without enough history, or with non-finite inputs, gets weight 0.
* The engine trades at the close after the decision date.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SLICE = 0.20
BLOCK_SESSIONS = 40
TRAIN_SESSIONS = 160
WARMUP_SESSIONS = 250

SMA_WINDOW = 15
MACD_FAST = 12
MACD_SLOW = 26
MACD_SIGNAL = 9
STOCH_WINDOW = 14
STOCH_SMOOTH = 3
RSI_WINDOW = 14

N_INPUTS = 7
KERNEL_CONSTANT = 2.0
KERNEL_GAMMA = 1.0 / N_INPUTS
SVR_COST = 1.0
SVR_EPSILON = 0.1
LOW_QUANTILE = 40.0
HIGH_QUANTILE = 60.0

SOLVER_TOL = 1e-7
SOLVER_MAX_ITER = 100
SOLVER_CENTERING = 0.1
SOLVER_STEP_FRACTION = 0.99

PAIR_I, PAIR_J = np.triu_indices(N_INPUTS, k=1)

SPECIAL_CLOSURES = ["2012-10-29", "2012-10-30", "2018-12-05", "2025-01-09"]


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> pd.Timestamp:
    first = pd.Timestamp(year, month, 1)
    offset = (weekday - first.day_of_week) % 7
    return first + pd.Timedelta(days=offset + 7 * (n - 1))


def _nearest_weekday(day: pd.Timestamp) -> pd.Timestamp:
    """Saturday holidays move to Friday, Sunday holidays to Monday."""
    if day.day_of_week == 5:
        return day - pd.Timedelta(days=1)
    if day.day_of_week == 6:
        return day + pd.Timedelta(days=1)
    return day


def _easter(year: int) -> pd.Timestamp:
    a = year % 19
    b, c = divmod(year, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    el = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * el) // 451
    month, day = divmod(h + el - 7 * m + 114, 31)
    return pd.Timestamp(year, month, day + 1)


def _nyse_holidays(first_year: int, last_year: int) -> np.ndarray:
    days = []
    for year in range(first_year, last_year + 1):
        new_year = pd.Timestamp(year, 1, 1)
        if new_year.day_of_week == 6:  # a Saturday New Year is not moved
            new_year = new_year + pd.Timedelta(days=1)
        may_end = pd.Timestamp(year, 5, 31)
        days += [
            new_year,
            _nth_weekday(year, 1, 0, 3),
            _nth_weekday(year, 2, 0, 3),
            _easter(year) - pd.Timedelta(days=2),
            may_end - pd.Timedelta(days=may_end.day_of_week),
            _nearest_weekday(pd.Timestamp(year, 7, 4)),
            _nth_weekday(year, 9, 0, 1),
            _nth_weekday(year, 11, 3, 4),
            _nearest_weekday(pd.Timestamp(year, 12, 25)),
        ]
        if year >= 2022:
            days.append(_nearest_weekday(pd.Timestamp(year, 6, 19)))
    days += [pd.Timestamp(day) for day in SPECIAL_CLOSURES]
    return np.array([np.datetime64(day.date(), "D") for day in days])


HOLIDAYS = _nyse_holidays(2010, 2060)
CALENDAR_START = np.datetime64("2010-01-01", "D")
BLOCK_ANCHOR = np.datetime64("2018-01-02", "D")


def _session_ordinal(date: pd.Timestamp) -> int:
    """NYSE sessions from the block anchor to ``date`` (negative before it)."""
    day = np.datetime64(date.date(), "D")
    to_day = np.busday_count(CALENDAR_START, day, holidays=HOLIDAYS)
    to_anchor = np.busday_count(CALENDAR_START, BLOCK_ANCHOR, holidays=HOLIDAYS)
    return int(to_day - to_anchor)


def _seeded_average(values: np.ndarray, n: int, alpha: float) -> np.ndarray:
    """Exponential smoothing seeded with the simple average of the first n values."""
    out = np.full(len(values), np.nan)
    seeded = np.concatenate(([values[:n].mean()], values[n:]))
    out[n - 1:] = pd.Series(seeded).ewm(alpha=alpha, adjust=False).mean().to_numpy()
    return out


def _indicators(close: np.ndarray) -> np.ndarray:
    """The seven indicators, one row per session (NaN during their warm-up)."""
    series = pd.Series(close)
    sma_gap = series - series.rolling(SMA_WINDOW).mean()

    fast = _seeded_average(close, MACD_FAST, 2.0 / (MACD_FAST + 1))
    slow = _seeded_average(close, MACD_SLOW, 2.0 / (MACD_SLOW + 1))
    line = fast - slow
    signal = np.full(len(close), np.nan)
    signal[MACD_SLOW - 1:] = _seeded_average(
        line[MACD_SLOW - 1:], MACD_SIGNAL, 2.0 / (MACD_SIGNAL + 1)
    )

    low = series.rolling(STOCH_WINDOW).min()
    high = series.rolling(STOCH_WINDOW).max()
    span = high - low
    fast_k = ((series - low) / span).where(span != 0.0, 0.5)
    fast_d = fast_k.rolling(STOCH_SMOOTH).mean()
    slow_d = fast_d.rolling(STOCH_SMOOTH).mean()
    williams_r = ((high - series) / span).where(span != 0.0, 0.5)

    change = np.diff(close)
    gain = _seeded_average(np.maximum(change, 0.0), RSI_WINDOW, 1.0 / RSI_WINDOW)
    loss = _seeded_average(np.maximum(-change, 0.0), RSI_WINDOW, 1.0 / RSI_WINDOW)
    total = gain + loss
    rsi = np.full(len(close), np.nan)
    rsi[1:] = np.where(total == 0.0, 50.0, 100.0 * gain / np.where(total == 0.0, 1.0, total))

    return np.column_stack(
        [
            sma_gap.to_numpy(),
            line - signal,
            fast_k.to_numpy(),
            fast_d.to_numpy(),
            slow_d.to_numpy(),
            rsi,
            williams_r.to_numpy(),
        ]
    )


def _features(u: np.ndarray) -> np.ndarray:
    """Feature map of (2 + u.v/7)^2, without its constant term."""
    linear = math.sqrt(2.0 * KERNEL_CONSTANT * KERNEL_GAMMA) * u
    squares = KERNEL_GAMMA * u * u
    cross = math.sqrt(2.0) * KERNEL_GAMMA * u[:, PAIR_I] * u[:, PAIR_J]
    return np.hstack([linear, squares, cross])


def _fit_svr(phi: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, float]:
    """Epsilon-SVR (weights, intercept) by a primal-dual interior-point method.

    a1 and a2 are the two sets of dual variables (inside 0..C), s1 and s2 the
    slacks of the tube constraints, xi1 and xi2 the tube violations.
    """
    n = len(y)
    z = np.column_stack([phi, np.ones(n)])
    penalty = np.ones(z.shape[1])
    penalty[-1] = 0.0  # the intercept is not penalised
    coef = np.zeros(z.shape[1])
    a1 = np.full(n, SVR_COST / 2.0)
    a2 = np.full(n, SVR_COST / 2.0)
    xi1 = np.maximum(y - SVR_EPSILON, 0.0) + 1.0
    xi2 = np.maximum(-y - SVR_EPSILON, 0.0) + 1.0
    s1 = SVR_EPSILON + xi1 - y
    s2 = SVR_EPSILON + xi2 + y

    for _ in range(SOLVER_MAX_ITER):
        room1 = SVR_COST - a1
        room2 = SVR_COST - a2
        mu = float(a1 @ s1 + a2 @ s2 + room1 @ xi1 + room2 @ xi2) / (4 * n)
        if mu < SOLVER_TOL:
            break
        target = SOLVER_CENTERING * mu
        fit = z @ coef
        res1 = SVR_EPSILON + xi1 - y + fit - s1
        res2 = SVR_EPSILON + xi2 + y - fit - s2
        c1 = target - a1 * s1
        c2 = target - a2 * s2
        c3 = target - room1 * xi1
        c4 = target - room2 * xi2
        d1 = s1 / a1 + xi1 / room1
        d2 = s2 / a2 + xi2 / room2
        g1 = c1 / a1 - c3 / room1 - res1
        g2 = c2 / a2 - c4 / room2 - res2
        theta = 1.0 / d1 + 1.0 / d2

        matrix = (z * theta[:, None]).T @ z + np.diag(penalty)
        rhs = z.T @ (g1 / d1 - g2 / d2 + a1 - a2) - penalty * coef
        d_coef = np.linalg.solve(matrix, rhs)
        d_fit = z @ d_coef
        da1 = (g1 - d_fit) / d1
        da2 = (g2 + d_fit) / d2
        dxi1 = (c3 + xi1 * da1) / room1
        dxi2 = (c4 + xi2 * da2) / room2
        ds1 = dxi1 + d_fit + res1
        ds2 = dxi2 - d_fit + res2

        values = np.concatenate([a1, a2, room1, room2, s1, s2, xi1, xi2])
        moves = np.concatenate([da1, da2, -da1, -da2, ds1, ds2, dxi1, dxi2])
        worst = float(np.max(-moves / values))
        step = 1.0 if worst <= SOLVER_STEP_FRACTION else SOLVER_STEP_FRACTION / worst

        coef = coef + step * d_coef
        a1 = a1 + step * da1
        a2 = a2 + step * da2
        s1 = s1 + step * ds1
        s2 = s2 + step * ds2
        xi1 = xi1 + step * dxi1
        xi2 = xi2 + step * dxi2

    return coef[:-1], float(coef[-1])


def _signal(close: np.ndarray, block_start: int) -> float:
    """+1, -1 or 0 for the session after the last close.

    ``block_start`` is the window position of the first session of that
    session's block (``len(close)`` if the block starts with it).
    """
    segment_start = block_start - TRAIN_SESSIONS - 1 - WARMUP_SESSIONS
    if segment_start < 0:
        return 0.0
    segment = close[segment_start:]
    if not np.isfinite(segment).all():
        return 0.0
    inputs = _indicators(segment)

    first_target = WARMUP_SESSIONS + 1
    targets = np.arange(first_target, first_target + TRAIN_SESSIONS)
    targets = targets[(segment[targets] > 0.0) & (segment[targets - 1] > 0.0)]
    if len(targets) < 2:
        return 0.0
    y = np.log(segment[targets] / segment[targets - 1])
    x_train = inputs[targets - 1]
    x_latest = inputs[-1:]
    if not (np.isfinite(x_train).all() and np.isfinite(x_latest).all()):
        return 0.0

    low = x_train.min(axis=0)
    span = x_train.max(axis=0) - low
    divisor = np.where(span > 0.0, span, 1.0)
    u_train = np.where(span > 0.0, 2.0 * (x_train - low) / divisor - 1.0, 0.0)
    u_latest = np.where(span > 0.0, 2.0 * (x_latest - low) / divisor - 1.0, 0.0)

    u_mean = u_train.mean(axis=0)
    u_std = u_train.std(axis=0, ddof=1)
    u_std = np.where(u_std > 0.0, u_std, 1.0)
    y_mean = float(y.mean())
    y_std = float(y.std(ddof=1))
    if not y_std > 0.0:
        y_std = 1.0

    phi_train = _features((u_train - u_mean) / u_std)
    phi_latest = _features((u_latest - u_mean) / u_std)
    coef, intercept = _fit_svr(phi_train, (y - y_mean) / y_std)

    fitted = (phi_train @ coef + intercept) * y_std + y_mean
    q_low, q_high = np.percentile(fitted, [LOW_QUANTILE, HIGH_QUANTILE])
    prediction = float((phi_latest @ coef + intercept)[0]) * y_std + y_mean

    if prediction > q_high:
        return 1.0
    if prediction < q_low:
        return -1.0
    return 0.0


class Strategy(BaseStrategy):
    universe = ["ZN=F", "GC=F", "CL=F", "6E=F", "ZC=F"]
    rebalance = "D"
    lookback = 460

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        # Sessions from the block's first session to the session after ctx.date.
        into_block = (_session_ordinal(ctx.date) + 1) % BLOCK_SESSIONS
        block_start = len(prices) - into_block
        return {
            ticker: SLICE * _signal(prices[ticker].to_numpy(dtype=float), block_start)
            for ticker in self.universe
        }
