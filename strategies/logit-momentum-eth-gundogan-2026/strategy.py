"""Walk-forward logistic-regression momentum on ether.

Paper: Gundogan, D. A. (2026), "Surviving the Fee Wall: A Deflated-Sharpe,
Overfitting-Aware Benchmark of Retail Algorithmic Trading Strategies for
Sub-$5,000 Accounts", Zenodo. doi:10.5281/zenodo.21187189

Rules (meta.json "rules"):
1. Trade only ETH-USD, on daily UTC closes. The target weight is either 100%
   long or 0% (cash), with no short positions and no leverage.
2. Features on day t for a candidate with L return lags and volatility window W:
   the L daily simple returns r(t), ..., r(t-L+1), plus the sample standard
   deviation of the last W daily returns ending on day t. L is between 3 and 10
   and W between 10 and 60 days.
3. The target for day t is 1 if r(t+1) is positive and 0 otherwise. Every
   candidate trains on the same days, starting with the first day that has 60
   daily returns behind it and ending with the last day whose next-day return is
   already known.
4. L2-regularised logistic regression with an unpenalised intercept, minimising
   0.5 * sum of squared slopes + C * summed log-loss, C between 0.0001 and 10.
   Each feature is standardised with its mean and standard deviation over the
   training days.
5. Anchored walk-forward: refit on the last calendar day of February, April,
   June, August, October and December, using all ETH-USD history up to that day.
   The first refit is on 2018-06-30; hold cash before it. Settings and
   coefficients stay fixed until the next refit.
6. At each refit, evaluate 50 candidate settings (L, W, C, threshold). L and W
   are uniform integers on [3, 10] and [10, 60], C is log-uniform on
   [0.0001, 10] and the threshold is uniform on [0.50, 0.65]. The candidates are
   drawn once by seeded random search and reused at every refit.
7. For each candidate, fit on the training days and apply it to those same days:
   position 1 if the predicted probability exceeds the threshold, else 0, earning
   the next day's return less 0.10% per unit of position change. Choose the
   highest annualised Sharpe ratio (mean / standard deviation * sqrt(365)); a
   candidate that is never long scores 0.
8. Each day, compute the chosen model's probability from the features at that
   day's close. Hold 100% ETH-USD if it is above the chosen threshold, otherwise
   cash.

Implementation notes
* The candidates are those of np.random.RandomState(42), drawn for each one in
  the order L = randint(3, 11), W = randint(10, 61), C = 10 ** uniform(-4, 1),
  threshold = uniform(0.50, 0.65). np.random is not allowed here, so the same
  Mersenne Twister stream and the same draws are reproduced below.
* The engine allows no state between calls, so the model is not cached: every
  call refits it on the history cut at the most recent refit date. The result
  depends only on that history, so it is the same between two refit dates.
* Standardisation uses the population standard deviation; a feature that is
  constant over the training days is set to 0.
* Fit: Newton (IRLS) from zero coefficients, at most 100 iterations, tolerance
  1e-8 on the largest coefficient step, step halving if the loss rises. If the
  training targets are all one class, that class frequency is predicted.
* In the in-sample score the position before the first training day is 0, so an
  initial entry is charged. The 0.10% fee enters the fitting objective only.
  Ties go to the candidate drawn first; zero standard deviation scores 0.
* ``expanding = True``: all history since the first ETH-USD close is used.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "ETH-USD"
SEED = 42
N_CANDIDATES = 50
FIRST_TRAIN_DAY = 60          # row of the first day with 60 daily returns behind it
FIRST_REFIT = pd.Timestamp("2018-06-30")
FEE = 0.001
DAYS_PER_YEAR = 365
MAX_ITER = 100
TOL = 1e-8
MIN_STEP = 1e-10


def _mt19937_words(seed: int) -> list[int]:
    """The first 624 32-bit outputs of MT19937 seeded as RandomState(seed)."""
    key: list[int] = []
    state = seed & 0xFFFFFFFF
    for pos in range(624):
        key.append(state)
        state = (1812433253 * (state ^ (state >> 30)) + pos + 1) & 0xFFFFFFFF
    for i in range(624):
        y = (key[i] & 0x80000000) | (key[(i + 1) % 624] & 0x7FFFFFFF)
        key[i] = key[(i + 397) % 624] ^ (y >> 1) ^ (0x9908B0DF if y & 1 else 0)
    words: list[int] = []
    for y in key:
        y ^= y >> 11
        y ^= (y << 7) & 0x9D2C5680
        y ^= (y << 15) & 0xEFC60000
        y ^= y >> 18
        words.append(y)
    return words


def _draw_candidates() -> tuple[tuple[int, int, float, float], ...]:
    """(L, W, C, threshold) for each candidate. 624 words are more than enough."""
    words = iter(_mt19937_words(SEED))

    def randint(low: int, high: int) -> int:  # [low, high), masked rejection
        span = high - 1 - low
        mask = (1 << span.bit_length()) - 1
        value = next(words) & mask
        while value > span:
            value = next(words) & mask
        return low + value

    def uniform(low: float, high: float) -> float:
        a = next(words) >> 5
        b = next(words) >> 6
        return low + (high - low) * ((a * 67108864.0 + b) / 9007199254740992.0)

    candidates = []
    for _ in range(N_CANDIDATES):
        lags = randint(3, 11)
        window = randint(10, 61)
        c = 10.0 ** uniform(-4.0, 1.0)
        threshold = uniform(0.50, 0.65)
        candidates.append((lags, window, c, threshold))
    return tuple(candidates)


CANDIDATES = _draw_candidates()


def _last_refit(date: pd.Timestamp) -> pd.Timestamp:
    """The latest last-day-of-an-even-month on or before ``date``."""
    if date.month % 2 == 0 and date.is_month_end:
        return date
    end = date.replace(day=1) - pd.Timedelta(days=1)
    if end.month % 2 != 0:
        end = end.replace(day=1) - pd.Timedelta(days=1)
    return end


def _features(returns: np.ndarray, days: np.ndarray, lags: int, window: int) -> np.ndarray:
    """One row per day: r(t) ... r(t-L+1), then the volatility of the last W returns."""
    lagged = returns[days[:, None] - np.arange(lags)]
    vol = returns[days[:, None] - np.arange(window)].std(axis=1, ddof=1)
    return np.column_stack((lagged, vol))


def _design(x: np.ndarray, mean: np.ndarray, scale: np.ndarray, varies: np.ndarray) -> np.ndarray:
    """Intercept column plus the features standardised with the training statistics."""
    z = np.where(varies, (x - mean) / scale, 0.0)
    return np.column_stack((np.ones(len(z)), z))


def _sigmoid(eta: np.ndarray) -> np.ndarray:
    return 0.5 * (1.0 + np.tanh(0.5 * eta))


def _fit_logistic(design: np.ndarray, y: np.ndarray, c: float) -> np.ndarray:
    theta = np.zeros(design.shape[1])
    if y.min() == y.max():
        theta[0] = np.inf if y[0] == 1.0 else -np.inf
        return theta
    penalty = np.ones(design.shape[1])
    penalty[0] = 0.0

    def loss(coef: np.ndarray) -> float:
        eta = design @ coef
        return float(0.5 * np.sum(penalty * coef ** 2) + c * np.sum(np.logaddexp(0.0, eta) - y * eta))

    current = loss(theta)
    for _ in range(MAX_ITER):
        p = _sigmoid(design @ theta)
        gradient = c * (design.T @ (p - y)) + penalty * theta
        hessian = c * ((design.T * (p * (1.0 - p))) @ design) + np.diag(penalty)
        step = np.linalg.solve(hessian, gradient)
        if np.max(np.abs(step)) < TOL:
            break
        size = 1.0
        trial = theta - step
        trial_loss = loss(trial)
        while trial_loss > current and size > MIN_STEP:
            size *= 0.5
            trial = theta - size * step
            trial_loss = loss(trial)
        if trial_loss > current:
            break
        theta, current = trial, trial_loss
    return theta


def _select_model(returns: np.ndarray) -> tuple:
    """Fit every candidate on ``returns`` (ending on the refit date) and keep the best."""
    days = np.arange(FIRST_TRAIN_DAY, len(returns) - 1)
    next_returns = returns[days + 1]
    target = (next_returns > 0.0).astype(float)

    best_score = -math.inf
    best: tuple = ()
    for lags, window, c, threshold in CANDIDATES:
        x = _features(returns, days, lags, window)
        varies = np.ptp(x, axis=0) > 0.0
        mean = x.mean(axis=0)
        scale = np.where(varies, x.std(axis=0), 1.0)
        design = _design(x, mean, scale, varies)
        theta = _fit_logistic(design, target, c)

        position = (_sigmoid(design @ theta) > threshold).astype(float)
        net = position * next_returns - FEE * np.abs(np.diff(position, prepend=0.0))
        spread = float(net.std(ddof=1))
        score = float(net.mean()) / spread * math.sqrt(DAYS_PER_YEAR) if spread > 0.0 else 0.0
        if score > best_score:
            best_score = score
            best = (lags, window, threshold, mean, scale, varies, theta)
    return best


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 30
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        refit = _last_refit(ctx.date)
        if refit < FIRST_REFIT:
            return {TICKER: 0.0}

        close = prices[TICKER].dropna()
        n_fit = int((close.index <= refit).sum())
        if n_fit < FIRST_TRAIN_DAY + 3:
            return {TICKER: 0.0}

        values = close.to_numpy(dtype=float)
        returns = np.concatenate(([np.nan], values[1:] / values[:-1] - 1.0))

        lags, window, threshold, mean, scale, varies, theta = _select_model(returns[:n_fit])
        today = _features(returns, np.array([len(returns) - 1]), lags, window)
        probability = float(_sigmoid(_design(today, mean, scale, varies) @ theta)[0])
        return {TICKER: 1.0 if probability > threshold else 0.0}
