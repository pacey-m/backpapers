"""Bitcoin timing with LASSO forecasts from ten cryptocurrencies.

Paper: dos Santos, S. E. C., Sebastião, H. and Silva, N. M. B. G. (2025), "Bitcoin
and Main Altcoins: Causality and Trading Strategies", Notas Económicas 59, 7-33.
doi:10.14195/2183-203x_59_1

Rules (meta.json "rules"):
1. For each of the ten coins and each UTC day compute four series: the log return
   of the close; the first difference of the log of the USD trading volume; the
   Parkinson range variance, (ln(High/Low))^2 / (4 ln 2); and Amihud illiquidity,
   |log return| / USD volume, multiplied by 1e8.
2. The predictors for Bitcoin's log return on day t are all four series of all ten
   coins at lags 1 to 7 days (t-1 to t-7), 10 x 4 x 7 = 280 variables.
3. On every day d, use a rolling window of the latest 714 observations (Bitcoin
   returns for days d-713 to d, each with its own lagged predictors). The model is
   re-estimated daily and forecasts the Bitcoin log return of day d+1 from the
   series on days d-6 to d.
4. Estimate the linear model by LASSO with an unpenalised intercept. Predictors are
   standardised with the mean and standard deviation of the estimation sample.
5. Choose the LASSO penalty with the lowest mean squared forecast error over the
   previous week: for each penalty on a grid, fit on the first 707 observations of
   the window, compute the mean squared error on the last 7, take the penalty with
   the smallest error, then re-fit with it on all 714 observations and forecast day
   d+1. Grid: 50 log-spaced values from the smallest penalty that sets all slopes
   to zero down to 0.001 of it.
6. If the forecast is above +0.0025, hold 100% of NAV in Bitcoin: buy if in cash,
   otherwise keep the position.
7. If the forecast is below -0.0025, hold cash: sell if holding Bitcoin, otherwise
   stay out.
8. If the forecast is between -0.25% and +0.25% inclusive, leave the position
   unchanged. The strategy starts in cash, is never short and trades only Bitcoin;
   the other nine coins always have zero weight.

Implementation notes
* The window needs 722 daily rows: 714 targets, 7 lags and 1 day for differences.
  No decision is made before a full window exists.
* A missing close, high or low is carried forward, as is a missing or zero volume.
  A range that is still unknown is set to zero.
* Volume units: the engine contract says volume x price is the value traded, while
  Yahoo quotes crypto volume in USD. The size of Bitcoin's median daily volume
  tells which was delivered (fewer than 21 million coins exist, and the USD figure
  is in the billions), so that USD volume is used in both cases.
* LASSO objective: (1/(2n))*||y - a - Xb||^2 + lambda*||b||_1. It is solved exactly
  by following the piecewise-linear solution path (LARS with the LASSO
  modification), so there is no convergence tolerance. A constant column gets a
  zero coefficient. The re-fit uses the same lambda value.
* Ties in validation error go to the larger penalty.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TRADED = "BTC-USD"
LAGS = 7
WINDOW = 714
VALIDATION = 7
ROWS = WINDOW + LAGS + 1
N_PENALTIES = 50
PENALTY_RATIO = 0.001
THRESHOLD = 0.0025
AMIHUD_SCALE = 1e8
MAX_BTC_COIN_VOLUME = 1e8  # a larger median Bitcoin volume can only be in USD
MAX_PATH_STEPS = 4000
COLLINEAR_TOL = 1e-10


def _lasso_path(gram: np.ndarray, corr: np.ndarray, penalties: np.ndarray) -> np.ndarray:
    """LASSO slopes (one column per penalty, penalties descending).

    ``gram`` is X'X/n and ``corr`` is X'y/n for standardised X and centred y.
    """
    size = corr.size
    coefs = np.zeros((size, penalties.size))
    lam = float(np.max(np.abs(corr)))
    done = int(np.sum(penalties >= lam))  # all slopes are zero at these
    if done == penalties.size:
        return coefs

    first = int(np.argmax(np.abs(corr)))
    active = [first]
    signs = [float(np.sign(corr[first]))]
    inverse = np.array([[1.0 / gram[first, first]]])  # inverse of the active Gram matrix
    usable = np.diag(gram) > 0.0
    full_u = np.zeros(size)
    full_w = np.zeros(size)

    for _ in range(MAX_PATH_STEPS):
        idx = np.array(active, dtype=int)
        sign = np.array(signs, dtype=float)
        # On this segment the active slopes are u - lambda * w.
        u = inverse @ corr[idx]
        w = inverse @ sign
        full_u = np.zeros(size)
        full_w = np.zeros(size)
        full_u[idx] = u
        full_w[idx] = w
        # ... and every correlation with the residual is a + lambda * d.
        a = corr - gram @ full_u
        d = gram @ full_w

        inactive = usable.copy()
        inactive[idx] = False
        with np.errstate(divide="ignore", invalid="ignore"):
            join_up = np.where(inactive & (1.0 - d > 0.0) & (a > 0.0), a / (1.0 - d), 0.0)
            join_down = np.where(inactive & (1.0 + d > 0.0) & (a < 0.0), -a / (1.0 + d), 0.0)
            drop = np.where(sign * w < 0.0, u / w, 0.0)
        join = np.minimum(np.maximum(join_up, join_down), lam)
        drop = np.where(drop > 0.0, np.minimum(drop, lam), 0.0)
        j = int(np.argmax(join))
        next_join = float(join[j])
        next_drop = float(drop.max()) if drop.size else 0.0
        next_lam = max(next_join, next_drop)

        count = int(np.sum(penalties >= next_lam))
        if count > done:
            coefs[idx, done:count] = u[:, None] - np.outer(w, penalties[done:count])
            done = count
        if done == penalties.size:
            return coefs
        lam = next_lam

        if next_drop >= next_join:  # an active slope reaches zero
            i = int(np.argmax(drop))
            keep = np.delete(np.arange(len(active)), i)
            inverse = inverse[np.ix_(keep, keep)] - np.outer(inverse[keep, i], inverse[i, keep]) / inverse[i, i]
            del active[i]
            del signs[i]
        else:  # a new predictor enters
            g = gram[idx, j]
            v = inverse @ g
            schur = float(gram[j, j] - g @ v)
            if schur <= COLLINEAR_TOL:
                usable[j] = False
                continue
            k = len(active)
            grown = np.empty((k + 1, k + 1))
            grown[:k, :k] = inverse + np.outer(v, v) / schur
            grown[:k, k] = -v / schur
            grown[k, :k] = -v / schur
            grown[k, k] = 1.0 / schur
            inverse = grown
            active.append(j)
            signs.append(1.0 if join_up[j] >= join_down[j] else -1.0)

    coefs[:, done:] = (full_u - lam * full_w)[:, None]
    return coefs


def _standardise(x: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Gram matrix, correlations and the scaling of one estimation sample."""
    constant = np.ptp(x, axis=0) == 0.0
    mean = x.mean(axis=0)
    std = np.where(constant, 1.0, x.std(axis=0))
    z = (x - mean) / std
    z[:, constant] = 0.0
    n = y.size
    gram = z.T @ z / n
    corr = z.T @ (y - y.mean()) / n
    return gram, corr, mean, std, constant


def _forecast(x: np.ndarray, y: np.ndarray, x_new: np.ndarray) -> float:
    """Choose the penalty on the last week, re-fit on the window and forecast."""
    split = y.size - VALIDATION
    x_fit, y_fit = x[:split], y[:split]
    gram, corr, mean, std, constant = _standardise(x_fit, y_fit)
    lam_max = float(np.max(np.abs(corr)))
    if lam_max <= 0.0:
        return float(y.mean())
    penalties = np.geomspace(lam_max, lam_max * PENALTY_RATIO, N_PENALTIES)
    coefs = _lasso_path(gram, corr, penalties)
    z_val = (x[split:] - mean) / std
    z_val[:, constant] = 0.0
    errors = y[split:, None] - (y_fit.mean() + z_val @ coefs)
    best = float(penalties[int(np.argmin((errors ** 2).mean(axis=0)))])

    gram, corr, mean, std, constant = _standardise(x, y)
    slopes = _lasso_path(gram, corr, np.array([best]))[:, 0]
    z_new = (x_new - mean) / std
    z_new[constant] = 0.0
    return float(y.mean() + z_new @ slopes)


class Strategy(BaseStrategy):
    universe = [
        "BTC-USD", "ETH-USD", "DOGE-USD", "BNB-USD", "XRP-USD",
        "ADA-USD", "LTC-USD", "TRX-USD", "LINK-USD", "ETC-USD",
    ]
    rebalance = "D"
    lookback = ROWS
    fields = ["high", "low", "volume"]

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if len(prices) < ROWS:
            return None
        close_table = prices[self.universe].ffill().iloc[-ROWS:]
        close = close_table.to_numpy(dtype=float)

        volume = ctx.bars["volume"][self.universe].iloc[-ROWS:]
        if float(volume[TRADED].median()) < MAX_BTC_COIN_VOLUME:
            volume = volume * close_table  # coins to USD
        dollar = volume.where(volume > 0.0).ffill().to_numpy(dtype=float)

        high_table = ctx.bars["high"][self.universe].iloc[-ROWS:]
        low_table = ctx.bars["low"][self.universe].iloc[-ROWS:]
        high = high_table.where(high_table > 0.0).ffill().to_numpy(dtype=float)
        low = low_table.where(low_table > 0.0).ffill().to_numpy(dtype=float)

        if not (np.isfinite(close).all() and (close > 0.0).all() and np.isfinite(dollar).all()):
            return None

        returns = np.diff(np.log(close), axis=0)
        volume_change = np.diff(np.log(dollar), axis=0)
        parkinson = np.nan_to_num(np.log(high[1:] / low[1:]) ** 2 / (4.0 * np.log(2.0)), nan=0.0)
        amihud = np.abs(returns) / dollar[1:] * AMIHUD_SCALE
        series = np.hstack([returns, volume_change, parkinson, amihud])

        days = series.shape[0]
        # Row i holds lags 1..7 of day i + 7; the last row is for day d+1.
        design = np.hstack([series[LAGS - lag:days + 1 - lag] for lag in range(1, LAGS + 1)])
        target = returns[LAGS:, self.universe.index(TRADED)]
        forecast = _forecast(design[:-1], target, design[-1])

        held = ctx.holdings.get(TRADED, 0.0) > 0.0
        if forecast > THRESHOLD and not held:
            return {TRADED: 1.0}
        if forecast < -THRESHOLD and held:
            return {TRADED: 0.0}
        return None
