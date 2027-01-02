"""Wavelet and SVR weekly forecast timing of the Nifty 50.

Paper: Jothimani, D., Shankar, R. and Yadav, S. S. (2016), "Discrete Wavelet
Transform-Based Prediction of Stock Index: A Study on National Stock Exchange
Fifty Index", Journal of Financial Management and Analysis 28(2), 35-49.
arXiv:1605.07278

Rules (meta.json "rules"):
1. Timing: act only on the first NYSE session of each calendar week, after its
   close. The resulting order trades INDY at the next session's close (the second
   trading day of the week). On all other days make no change.
2. Weekly series: take one Nifty 50 (^NSEI) close per week, the close on that
   first session of the week (the latest available close if India had no trading
   that day). The series starts in 2015.
3. Decomposition: apply a 3-level Haar MODWT to the weekly closes using only past
   values. Start with V0 = the close. For level j = 1, 2, 3 with d = 2^(j-1):
   Wj(t) = (V(j-1)(t) - V(j-1)(t-d)) / 2 and Vj(t) = (V(j-1)(t) + V(j-1)(t-d)) / 2.
   The four subseries are W1, W2, W3 and V3, and they sum to the close. Drop the
   first 7 weeks, where the filter is incomplete (our choice).
4. Stationarity: model W1 and W2 in levels. Model W3 and V3 as first differences
   (value this week minus value last week).
5. Inputs: predict next week's value of each modelled subseries from its latest p
   values, with p = 4 for W1, 4 for W2, 7 for W3 and 5 for V3. Standardise each
   subseries to z-scores with the mean and standard deviation of the training
   window (the use of the training window is our choice).
6. Model: fit one epsilon-insensitive support vector regression per subseries,
   with a radial basis kernel and gamma = 1/p (our choice). Choose C from 2^-3,
   2^-1, ..., 2^15 and epsilon from 2^-7, 2^-5, 2^-3, 2^-1 (the epsilon values are
   our choice) by lowest mean squared error in 5-fold cross-validation on
   contiguous blocks of the training window (our choice).
7. Training window: no position until 286 weekly closes exist (70% of the paper's
   409). The first fit uses the first 286 weeks. Refit, including the parameter
   search, every 52 weeks on all weeks from the start: with N weeks available,
   train on the first 286 + 52 x floor((N - 286) / 52) weeks (the expanding window
   and yearly refit are our choice).
8. Forecast: turn each prediction back into its original scale (undo the z-score,
   and for W3 and V3 add the predicted difference to the current value). The
   forecast of next week's close is the sum of the four subseries forecasts.
9. Buy: if the forecast for next week is above this week's close and INDY is not
   held, put 100% of NAV into INDY (full size is our choice).
10. Sell: if the forecast for next week is below this week's close and INDY is
    held, sell all of it and stay in cash. Otherwise keep the current position
    unchanged. No short positions.
11. Stop after wrong calls: for each week k, set E(k) = 1 if the forecast for week
    k, made in week k-1, was above the close of week k-1 but the close of week k
    was equal to or below it; otherwise 0. If INDY is held and E = 1 for each of
    the three latest weeks, sell everything this week, even if the new forecast is
    higher (this priority is our choice). The buy rule applies again from the
    following week. The strategy is expected to be in cash a substantial part of
    the time.

Implementation notes
* A calendar week is an ISO week; its first session is the first row of that week.
  ^NSEI is forward-filled and is only a signal (its weight is always 0).
* The SVR dual is solved in beta = alpha - alpha*, with the intercept absorbed
  into the kernel (K + 1): minimise 0.5 b'(K+1)b - y'b + eps*|b|_1 subject to
  |b_i| <= C. The solver is over-relaxed ADMM from zero with a fixed number of
  iterations, iterating in single precision. Its penalty depends only on C, so
  one matrix inverse serves every problem with that penalty. All folds and
  (C, eps) pairs are solved together, one column each.
* The cross-validation error is pooled over all held-out samples. Ties go to the
  smaller C, then the larger epsilon.
* The three past forecasts in rule 11 use the model currently in force, each with
  data only up to the week before the forecast week.
* No state is kept between calls, so the model is refitted at every weekly
  decision. The fit depends only on the training weeks, so it changes only every
  52 weeks, as rule 7 requires.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL = "^NSEI"
TRADED = "INDY"
SERIES_START = "2015-01-01"
LAGS = (4, 4, 7, 5)                      # W1, W2, W3, V3
DIFFERENCED = (False, False, True, True)
DROPPED_WEEKS = 7
FIRST_TRAIN = 286
REFIT_EVERY = 52
FOLDS = 5
WRONG_CALLS = 3
ITERATIONS = 200
RELAXATION = 1.6
PENALTY_MIN = 0.05
PENALTY_MAX = 8.0
TIE_TOLERANCE = 1e-6
C_EXPONENTS = range(-3, 16, 2)           # ascending, so ties take the smaller C
EPS_EXPONENTS = (-1, -3, -5, -7)         # descending, so ties take the larger epsilon
C_GRID = np.array([2.0 ** c for c in C_EXPONENTS for _ in EPS_EXPONENTS])
EPS_GRID = np.array([2.0 ** e for _ in C_EXPONENTS for e in EPS_EXPONENTS])


def _decompose(close: np.ndarray) -> np.ndarray:
    """Causal Haar MODWT: rows W1, W2, W3, V3 (NaN where the filter is incomplete)."""
    smooth = close
    details = []
    for lag in (1, 2, 4):
        lagged = np.full(len(close), np.nan)
        lagged[lag:] = smooth[:-lag]
        details.append((smooth - lagged) / 2.0)
        smooth = (smooth + lagged) / 2.0
    return np.vstack(details + [smooth])


def _modelled(components: np.ndarray) -> list[np.ndarray]:
    """The four modelled subseries, one value per week, NaN for weeks not used."""
    out = []
    for row, differenced in zip(components, DIFFERENCED):
        series = np.diff(row, prepend=np.nan) if differenced else row.copy()
        series[:DROPPED_WEEKS + int(differenced)] = np.nan
        out.append(series)
    return out


def _kernel(a: np.ndarray, b: np.ndarray, lags: int) -> np.ndarray:
    """Radial basis kernel with gamma = 1/p, plus 1 for the intercept."""
    distance = ((a[:, None, :] - b[None, :, :]) ** 2).sum(axis=2)
    return np.exp(-distance / lags) + 1.0


def _solve(gram: np.ndarray, target: np.ndarray, c: np.ndarray, eps: np.ndarray,
           mask: np.ndarray) -> np.ndarray:
    """ADMM for the SVR dual, one problem per column; mask = 0 leaves a sample out.

    ``c`` must be ascending, so that columns sharing a penalty are adjacent.
    """
    penalty = np.clip(1.0 / c, PENALTY_MIN, PENALTY_MAX)
    identity = np.eye(len(target))
    groups = []
    for value in np.unique(penalty):
        columns = np.flatnonzero(penalty == value)
        inverse = np.linalg.inv(gram + value * identity).astype(np.float32)
        groups.append((inverse, slice(int(columns[0]), int(columns[-1]) + 1)))

    goal = target[:, None].astype(np.float32)
    rho = penalty.astype(np.float32)
    shrink = (eps / penalty).astype(np.float32)
    bound = (mask * c).astype(np.float32)
    low_shrink, low_bound = -shrink, -bound
    x = np.zeros(mask.shape, dtype=np.float32)
    z = np.zeros_like(x)
    u = np.zeros_like(x)
    work = np.zeros_like(x)
    keep = np.float32(1.0 - RELAXATION)
    relax = np.float32(RELAXATION)
    for _ in range(ITERATIONS):
        np.subtract(z, u, out=work)
        work *= rho
        work += goal
        for inverse, columns in groups:
            x[:, columns] = inverse @ work[:, columns]
        x *= relax
        np.multiply(z, keep, out=work)
        x += work
        u += x
        np.clip(u, low_shrink, shrink, out=work)
        np.subtract(u, work, out=z)
        np.clip(z, low_bound, bound, out=z)
        u -= z
    return z.astype(np.float64)


def _fit(series: np.ndarray, lags: int) -> tuple[np.ndarray, np.ndarray, float, float]:
    """Parameter search and final fit on one training subseries (no NaN)."""
    mean = float(series.mean())
    std = float(series.std())
    if std <= 0.0:
        std = 1.0
    z = (series - mean) / std
    inputs = np.column_stack([z[lags - i:len(z) - i] for i in range(1, lags + 1)])
    target = z[lags:]
    samples = len(target)
    gram = _kernel(inputs, inputs, lags)

    held_out = np.zeros((samples, FOLDS))
    for fold, block in enumerate(np.array_split(np.arange(samples), FOLDS)):
        held_out[block, fold] = 1.0
    pairs = len(C_GRID)
    left_out = np.tile(held_out, (1, pairs))      # columns: every fold of pair 0, then pair 1, ...
    beta = _solve(gram, target, np.repeat(C_GRID, FOLDS), np.repeat(EPS_GRID, FOLDS), 1.0 - left_out)
    squared = (gram @ beta - target[:, None]) ** 2 * left_out
    error = squared.sum(axis=0).reshape(pairs, FOLDS).sum(axis=1) / samples
    best = int(np.flatnonzero(error <= error.min() * (1.0 + TIE_TOLERANCE))[0])

    final = _solve(gram, target, C_GRID[best:best + 1], EPS_GRID[best:best + 1],
                   np.ones((samples, 1)))[:, 0]
    return inputs, final, mean, std


def _fit_models(train_close: np.ndarray) -> list[tuple[np.ndarray, np.ndarray, float, float]]:
    """One model per subseries, from the training weeks only."""
    series = _modelled(_decompose(train_close))
    return [_fit(s[~np.isnan(s)], lags) for s, lags in zip(series, LAGS)]


class Strategy(BaseStrategy):
    universe = ["^NSEI", "INDY"]
    rebalance = "D"
    lookback = 1380                      # about 286 weeks
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        # Only the first session of an ISO week can change anything.
        today, previous = prices.index[-1], prices.index[-2]
        if tuple(today.isocalendar())[:2] == tuple(previous.isocalendar())[:2]:
            return None

        history = prices.loc[prices.index >= pd.Timestamp(SERIES_START)]
        iso = history.index.isocalendar()
        week = iso["year"].to_numpy(dtype="int64") * 100 + iso["week"].to_numpy(dtype="int64")
        first_of_week = np.r_[True, week[1:] != week[:-1]]
        close = history[SIGNAL].ffill().to_numpy(dtype=float)[first_of_week]
        close = close[~np.isnan(close)]
        weeks = len(close)
        if weeks < FIRST_TRAIN:
            return None

        train = FIRST_TRAIN + REFIT_EVERY * ((weeks - FIRST_TRAIN) // REFIT_EVERY)
        models = _fit_models(close[:train])
        components = _decompose(close)
        series = _modelled(components)

        # Forecasts made in the three previous weeks and in this one (the last entry).
        origins = range(weeks - 1 - WRONG_CALLS, weeks)
        forecasts = [self._forecast(origin, models, series, components) for origin in origins]

        held = TRADED in ctx.holdings
        wrong = all(
            forecast > close[origin] and close[origin + 1] <= close[origin]
            for origin, forecast in zip(origins[:-1], forecasts[:-1])
        )
        if held and wrong:
            return {TRADED: 0.0}
        if not held and forecasts[-1] > close[-1]:
            return {TRADED: 1.0}
        if held and forecasts[-1] < close[-1]:
            return {TRADED: 0.0}
        return None

    def _forecast(self, origin: int, models: list, series: list[np.ndarray], components: np.ndarray) -> float:
        """Forecast of the close of week origin + 1 from data up to week origin."""
        total = 0.0
        for i, (inputs, beta, mean, std) in enumerate(models):
            lags = LAGS[i]
            latest = (series[i][origin - lags + 1:origin + 1][::-1] - mean) / std
            value = float(_kernel(latest[None, :], inputs, lags)[0] @ beta) * std + mean
            if DIFFERENCED[i]:
                value += float(components[i, origin])
            total += value
        return total
