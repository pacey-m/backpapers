"""Polynomial-kernel SVM timing of the S&P 500 on technical indicators.

Paper: Ozimek, K. (2026), "Regime-conditional Distributional Comparison of
Trading Strategies: A GAMLSS/ZAGA Framework Applied to the S&P 500", SSRN.
doi:10.2139/ssrn.7058418 (arXiv:2606.31251)

Rules (meta.json "rules"):
1. Use daily closes of the S&P 500 index (^GSPC) for all inputs. The target for
   session t is the log return ln(P_t / P_{t-1}). Trade SPY; ^GSPC always has
   weight 0.
2. For every session compute seven indicators from closes. (a) Close minus its
   15-session simple moving average. (b) MACD line (12-session EMA minus
   26-session EMA) minus its 9-session EMA. EMAs use alpha = 2/(n+1) and are
   seeded with a simple average (our choice). (c-e) Stochastic oscillator: fast
   %K = (close - lowest close of 14 sessions) / (highest close of 14 - lowest
   close of 14); fast %D = 3-session simple average of fast %K; slow %D =
   3-session simple average of fast %D. (f) 14-session RSI with Wilder
   smoothing. (g) 14-session Williams %R = (highest close of 14 - close) /
   (highest close of 14 - lowest close of 14). Highs and lows are taken from
   closes (our choice).
3. Lag all indicators by one session: the model pairs the indicators at the
   close of session t-1 with the return of session t. On decision date D, the
   forecast is made from the indicators at the close of D.
4. Walk forward in non-overlapping blocks of 40 sessions. The model is fitted
   once per block on the 160 (indicator, next-session return) pairs that end at
   the last close before the block's first session, and is then held fixed for
   the whole block. Block number = floor(weekdays from 2002-01-02 to D x
   252/261 / 40), which approximates 40 NYSE sessions (our choice). A block's
   first session is the first session with that block number.
5. Rescale each indicator to [-1, 1] as 2 x (x - min) / (max - min) - 1, with
   min and max taken over the 160 training rows only. Apply the same min and max
   to the block's later observations, without clipping.
6. Fit an epsilon-insensitive support vector regression with kernel
   k(x, z) = (2 + x'z / 7)^2. Cost C = 1, epsilon = 0.1, and the training target
   standardised to zero mean and unit standard deviation (all three our choice,
   following the defaults of the software the paper uses).
7. Compute the fitted values on the 160 training rows and take their 40th and
   60th percentiles (linear interpolation), q40 and q60.
8. Each session, forecast with the current block's model. If the forecast is
   above q60, hold SPY at +100% of NAV. If it is below q40, hold SPY at -100%
   (short). Otherwise hold 0% (cash). Rebalance daily. The position is expected
   to be long only part of the time, with a large share of sessions short or in
   cash.

Implementation notes
* No state is kept between calls, so the model is refitted on every decision.
  The training window depends only on the block's first session, and the
  recursive indicators (EMAs, RSI) start a fixed 150 sessions before the first
  training row, so every decision in a block gets the same model.
* The SVR dual is solved in b = alpha - alpha* (sum(b) = 0, |b| <= C) by
  pairwise (SMO) updates with second-order working-set selection, as in libsvm,
  to a KKT violation below 1e-3.
* The intercept and the undoing of the target standardisation shift or rescale
  the forecast and both thresholds alike, so neither changes the signal. Both
  are left out: fitted values and forecasts are kernel expansions sum(b_i k_i).
* The target's standard deviation is the sample one (n - 1).
* A flat 14-session range sets fast %K and Williams %R to 0.5. An indicator that
  is constant over the training rows is set to 0. An RSI with no price change at
  all is 50.
* If the window is too short for the fixed warm-up, or the target is constant,
  SPY is held at 0.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TRADED = "SPY"
SIGNAL = "^GSPC"

SMA_SESSIONS = 15
MACD_FAST = 12
MACD_SLOW = 26
MACD_SIGNAL = 9
STOCH_SESSIONS = 14
STOCH_SMOOTH = 3
RSI_SESSIONS = 14

BLOCK_SESSIONS = 40
BLOCK_ANCHOR = np.datetime64("2002-01-02")
SESSIONS_PER_YEAR = 252
WEEKDAYS_PER_YEAR = 261
TRAIN_ROWS = 160
WARMUP_ROWS = 150

KERNEL_OFFSET = 2.0
KERNEL_SCALE = 7.0
SVR_COST = 1.0
SVR_EPSILON = 0.1
SVR_TOLERANCE = 1e-3
SVR_MAX_ITER = 100_000

LOW_QUANTILE = 0.40
HIGH_QUANTILE = 0.60


def _smooth(values: np.ndarray, n: int, alpha: float) -> np.ndarray:
    """Exponential smoothing seeded with the simple average of the first n values."""
    out = np.full(len(values), np.nan)
    level = float(values[:n].mean())
    out[n - 1] = level
    for k in range(n, len(values)):
        level += alpha * (float(values[k]) - level)
        out[k] = level
    return out


def _indicators(close: np.ndarray) -> np.ndarray:
    """The seven indicators, one row per session (NaN until each is defined)."""
    series = pd.Series(close)

    distance = series - series.rolling(SMA_SESSIONS).mean()

    fast = _smooth(close, MACD_FAST, 2.0 / (MACD_FAST + 1))
    slow = _smooth(close, MACD_SLOW, 2.0 / (MACD_SLOW + 1))
    macd = fast - slow
    first = MACD_SLOW - 1
    signal = np.full(len(close), np.nan)
    signal[first:] = _smooth(macd[first:], MACD_SIGNAL, 2.0 / (MACD_SIGNAL + 1))

    lowest = series.rolling(STOCH_SESSIONS).min()
    highest = series.rolling(STOCH_SESSIONS).max()
    span = highest - lowest
    fast_k = ((series - lowest) / span).mask(span == 0.0, 0.5)
    fast_d = fast_k.rolling(STOCH_SMOOTH).mean()
    slow_d = fast_d.rolling(STOCH_SMOOTH).mean()
    williams = ((highest - series) / span).mask(span == 0.0, 0.5)

    change = np.diff(close)
    gain = _smooth(np.maximum(change, 0.0), RSI_SESSIONS, 1.0 / RSI_SESSIONS)
    loss = _smooth(np.maximum(-change, 0.0), RSI_SESSIONS, 1.0 / RSI_SESSIONS)
    total = pd.Series(gain + loss)
    strength = (100.0 * pd.Series(gain) / total).mask(total == 0.0, 50.0)
    rsi = np.concatenate(([np.nan], strength.to_numpy()))

    return np.column_stack([
        distance.to_numpy(),
        macd - signal,
        fast_k.to_numpy(),
        fast_d.to_numpy(),
        slow_d.to_numpy(),
        rsi,
        williams.to_numpy(),
    ])


def _fit_svr(kernel: np.ndarray, target: np.ndarray) -> np.ndarray:
    """Dual coefficients b = alpha - alpha* of the epsilon-insensitive SVR.

    Minimises 0.5 b'Kb - y'b + eps * sum|b| with sum(b) = 0 and |b_i| <= C.
    """
    coef = np.zeros(len(target))
    residual = target.copy()  # y - Kb
    diag = np.diag(kernel).copy()
    for _ in range(SVR_MAX_ITER):
        # Gain per unit from raising (up) or cost from lowering (down) each b_i.
        up = np.where(coef < 0.0, residual + SVR_EPSILON, residual - SVR_EPSILON)
        up[coef >= SVR_COST] = -np.inf
        down = np.where(coef > 0.0, residual - SVR_EPSILON, residual + SVR_EPSILON)
        down[coef <= -SVR_COST] = np.inf

        i = int(np.argmax(up))
        best = up[i]
        if best - down.min() < SVR_TOLERANCE:
            break
        violation = best - down
        curvature = np.maximum(diag + diag[i] - 2.0 * kernel[i], 1e-12)
        j = int(np.argmax(np.where(violation > 0.0, violation * violation / curvature, -1.0)))

        # The step stops at the box edge or where a coefficient crosses zero.
        room_i = -coef[i] if coef[i] < 0.0 else SVR_COST - coef[i]
        room_j = coef[j] if coef[j] > 0.0 else SVR_COST + coef[j]
        step = min(violation[j] / curvature[j], room_i, room_j)

        coef[i] += step
        coef[j] -= step
        residual -= step * (kernel[i] - kernel[j])
    return coef


def _kernel(left: np.ndarray, right: np.ndarray) -> np.ndarray:
    return (KERNEL_OFFSET + left @ right.T / KERNEL_SCALE) ** 2


class Strategy(BaseStrategy):
    universe = ["SPY", "^GSPC"]
    rebalance = "D"
    lookback = 420

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {TRADED: 0.0, SIGNAL: 0.0}
        close = prices[SIGNAL].to_numpy(dtype=float)

        dates = prices.index.values.astype("datetime64[D]")
        weekdays = np.busday_count(BLOCK_ANCHOR, dates)
        blocks = (weekdays * SESSIONS_PER_YEAR) // (WEEKDAYS_PER_YEAR * BLOCK_SESSIONS)
        block_start = int(np.searchsorted(blocks, blocks[-1]))

        # Training features are at sessions block_start-161 .. block_start-2,
        # their targets are the returns of sessions block_start-160 .. block_start-1.
        offset = block_start - TRAIN_ROWS - 1 - WARMUP_ROWS
        if offset < 0:
            return flat
        features = _indicators(close[offset:])
        train = features[WARMUP_ROWS:WARMUP_ROWS + TRAIN_ROWS]
        target = np.log(
            close[block_start - TRAIN_ROWS:block_start]
            / close[block_start - TRAIN_ROWS - 1:block_start - 1]
        )

        low = train.min(axis=0)
        width = train.max(axis=0) - low
        usable = width > 0.0
        divisor = np.where(usable, width, 1.0)
        x_train = np.where(usable, 2.0 * (train - low) / divisor - 1.0, 0.0)
        x_now = np.where(usable, 2.0 * (features[-1] - low) / divisor - 1.0, 0.0)

        spread = float(target.std(ddof=1))
        if not spread > 0.0:
            return flat
        y_train = (target - target.mean()) / spread

        gram = _kernel(x_train, x_train)
        coef = _fit_svr(gram, y_train)
        fitted = gram @ coef
        q_low, q_high = np.quantile(fitted, [LOW_QUANTILE, HIGH_QUANTILE])
        forecast = float(_kernel(x_now[None, :], x_train)[0] @ coef)

        if forecast > q_high:
            return {TRADED: 1.0, SIGNAL: 0.0}
        if forecast < q_low:
            return {TRADED: -1.0, SIGNAL: 0.0}
        return flat
