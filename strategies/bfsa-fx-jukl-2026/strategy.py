"""Bias-corrected feature selection (BFSA-Fixed) for next-day FX direction.

Paper: Jukl, D. and Lánský, J. (2026), "Bias-Corrected Feature Selection for
Short-Horizon FX Trading: Evidence from Liquid Currency Pairs", Metrics 3, 6.
doi:10.3390/metrics3010006

Rules (meta.json "rules"):
1. Trade 14 pairs (AUD_USD, EUR_USD, GBP_USD, NZD_USD, USD_CAD, USD_CHF,
   USD_JPY, AUD_CAD, AUD_JPY, EUR_AUD, EUR_CHF, EUR_GBP, EUR_JPY, GBP_JPY).
   Every weekday, each pair's weight is its position (+1, -1 or 0) divided by
   14, so gross exposure is at most 1. Each pair has its own model, and all
   steps below are run pair by pair.
2. Candidate features at day t use closes P up to t only; r is the daily log
   return and all standard deviations are sample ones. F1-F5: log return over
   1, 5, 10, 20 and 60 days. F6: 20-day mean of r. F7: 20-day std of r.
   F8: (r_t - F6) / F7. F9, F10: 5-day and 10-day std of r. F11: 5-day std /
   20-day std. F12: std of only the negative r among the last 20 (0 if fewer
   than two). F13: maximum peak-to-trough decline of P within the last 60
   closes. F14: 14-day RSI with Wilder smoothing. F15: (P_t - min) /
   (max - min) over the last 14 closes. F16: 20-day simple average of P.
   F17: (10-day average - 50-day average) / P_t. F18a, F18b: 12-day and 26-day
   EMA of P. F19: MACD = EMA12 - EMA26. F20: MACD minus its 9-day EMA.
   F21: Bollinger width, (upper - lower) / SMA20, with bands at SMA20 +/- 2 std
   of P over 20 days. F22: (P_t - SMA20) / (upper - lower). F23, F24: skewness
   and excess kurtosis of r over 60 days. F25: lag-1 autocorrelation of r over
   60 days. F26: mean of sign(r) over 20 days. F27: OLS slope of ln P on time
   over 60 days. F28: |r_t|. F31: 1 if the 20-day std is above its median over
   the last 252 days (the current day included), else 0. The paper's spread
   features (F29, F30) and its optional dollar-index correlation (F32) are left
   out.
3. The label of day t is 1 if ln(P_{t+1} / P_t) > 0 and 0 otherwise.
4. Walk forward in blocks of 21 weekdays. At each refit day d, take the 315
   most recent days with a known label (ending at d-1): the first 252 are the
   training set T and the last 63 the validation set V. The model fitted at d is
   used for the decisions on d and the following 20 weekdays. The first refit
   is the first day on which all 315 rows have complete features, and later
   refits are every 21 days from it.
5. Standardise every feature with the mean and standard deviation of T only,
   and apply these same values to V, to the refit sample and to the following
   decision days. A feature with zero std in T is set to 0.
6. The learner is a logistic regression of the label on the chosen features,
   with an intercept and an L2 penalty (C = 1, intercept not penalised).
7. A forecast probability above 0.5 gives position +1, below 0.5 gives -1, and
   exactly 0.5 gives 0. There is no neutral band.
8. Score a feature subset S as follows. Fit the learner on T using S and set
   positions s_t on V. Net daily return = s_t * ln(P_{t+1}/P_t) - 0.0002 *
   |s_t - s_{t-1}|, with s = 0 before the first day of V. Sharpe = mean / std
   of these returns times sqrt(252) (0 if std is 0). BiasDev = (long days -
   short days) / (long + short days). J(S) = Sharpe - lambda * |BiasDev|.
9. Search for exactly k = 10 features by annealed local search. Start from a
   random subset. For 100 iterations, propose a neighbour by swapping one
   chosen feature for one unchosen feature. Accept it if J does not fall,
   otherwise accept with probability exp(-(J_current - J_new) / T_i), where
   T_i = 1.0 * 0.95^i. Keep the best subset seen. One restart, fixed seed.
10. Choose lambda once per pair, at the first refit, and hold it constant.
    Split that refit's 315 rows into five contiguous blocks of 63. For each
    lambda, and for each block in turn, use the block as V and the other four
    as T, run the feature search, and compute on the held-out block Score =
    MSE * (1 + D^1.5). MSE is the mean squared gap between forecast probability
    and label, and D = |share of long positions - 0.5| / 0.5. Average over the
    five blocks; the lowest wins (smaller lambda on ties). Coarse grid: 5, 10,
    20, 30, 40 for the seven dollar pairs and 10, 20, 30, 40, 50 for the seven
    crosses. Then test 0.9, 1.0 and 1.1 times the best coarse value and take
    the best.
11. At each refit, run the feature search with the fixed lambda on T and V.
    Then refit the logistic regression with the best subset on all 315 rows,
    and use it to forecast only the following 21 weekdays.

Implementation notes
* All history is used (expanding), so row positions are stable between calls.
  F31 needs 272 closes, so the first complete row is 271 and the first refit is
  row 271 + 315 = 586. Before it every weight is zero.
* A ratio with a zero denominator is set to 0.
* RSI and EMAs are recursive from the first close (RSI smoothing 1/14).
* F25 correlates the last 60 returns with the 60 returns one day earlier.
* D uses the share of all held-out days that are long. The 1.0 times point of
  the fine grid reuses the coarse score.
* If a fit sample has one label only, that class is predicted.
* The search draws from a SplitMix64 sequence seeded by the pair's position,
  the refit number and, in the lambda search, the block and lambda position.
* Memo: lambdas and fitted models are stored on the instance only to save time.
  Each is keyed on the full price history it was computed from, so a stored
  result equals one recomputed from scratch.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WARMUP = 271                  # rows before the first complete feature row
N_TRAIN = 252
N_VALID = 63
N_FIT = N_TRAIN + N_VALID
FIRST_REFIT = WARMUP + N_FIT  # row position of the first refit day
REFIT_EVERY = 21

N_FEATURES = 30
SUBSET_SIZE = 10
ITERATIONS = 100
START_TEMP = 1.0
COOLING = 0.95
COST = 0.0002
ANNUALISE = 252.0
PENALTY = 1.0                 # 1 / C
NEWTON_STEPS = 25
TOLERANCE = 1e-6

N_BLOCKS = 5
COARSE_DOLLAR = (5.0, 10.0, 20.0, 30.0, 40.0)
COARSE_CROSS = (10.0, 20.0, 30.0, 40.0, 50.0)
FINE_LOW = 0.9
FINE_HIGH = 1.1

SEED = 20260101
MASK = (1 << 64) - 1
GOLDEN = 0x9E3779B97F4A7C15


def _mix(z: int) -> int:
    z &= MASK
    z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & MASK
    z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & MASK
    return z ^ (z >> 31)


def _uniforms(key: tuple[int, ...], count: int) -> list[float]:
    """Deterministic pseudo-random numbers in [0, 1) for one search."""
    state = SEED
    for part in key:
        state = _mix(state + part + GOLDEN)
    draws = []
    for _ in range(count):
        state = (state + GOLDEN) & MASK
        draws.append((_mix(state) >> 11) / float(1 << 53))
    return draws


def _windows(x: np.ndarray, size: int, count: int) -> np.ndarray:
    """The last ``count`` rolling windows of length ``size``."""
    return np.lib.stride_tricks.sliding_window_view(x, size)[-count:]


def _ratio(num: np.ndarray, den: np.ndarray) -> np.ndarray:
    return np.divide(num, den, out=np.zeros_like(num), where=den != 0)


def _smooth(x: np.ndarray, alpha: float) -> np.ndarray:
    return pd.Series(x).ewm(alpha=alpha, adjust=False).mean().to_numpy()


def _features(p: np.ndarray, start: int) -> np.ndarray:
    """The 30 features for rows ``start`` to the end of ``p`` (start >= WARMUP)."""
    m = len(p) - start
    tail = p[start - WARMUP:]
    logp = np.log(tail)
    r = np.diff(logp)
    price = tail[-m:]

    momentum = [logp[-m:] - logp[-m - n:-n] for n in (1, 5, 10, 20, 60)]

    # 20-day std of r, with the 251 earlier values needed for its median
    vol = _windows(r, 20, m + 251).std(axis=1, ddof=1)
    std20 = vol[-m:]
    high_vol = (std20 > np.median(_windows(vol, 252, m), axis=1)).astype(float)

    r20 = _windows(r, 20, m)
    mean20 = r20.mean(axis=1)
    zscore = _ratio(r[-m:] - mean20, std20)
    std5 = _windows(r, 5, m).std(axis=1, ddof=1)
    std10 = _windows(r, 10, m).std(axis=1, ddof=1)

    negative = r20 < 0
    count = negative.sum(axis=1)
    neg_mean = np.where(negative, r20, 0.0).sum(axis=1) / np.maximum(count, 1)
    neg_ss = np.where(negative, (r20 - neg_mean[:, None]) ** 2, 0.0).sum(axis=1)
    downside = np.where(count >= 2, np.sqrt(neg_ss / np.maximum(count - 1, 1)), 0.0)

    w60 = _windows(tail, 60, m)
    drawdown = (1.0 - w60 / np.maximum.accumulate(w60, axis=1)).max(axis=1)

    change = np.diff(p)
    gain = _smooth(np.maximum(change, 0.0), 1.0 / 14.0)[-m:]
    loss = _smooth(np.maximum(-change, 0.0), 1.0 / 14.0)[-m:]
    rsi = _ratio(100.0 * gain, gain + loss)

    w14 = _windows(tail, 14, m)
    low14 = w14.min(axis=1)
    stochastic = _ratio(price - low14, w14.max(axis=1) - low14)

    w20 = _windows(tail, 20, m)
    sma20 = w20.mean(axis=1)
    trend = (_windows(tail, 10, m).mean(axis=1) - _windows(tail, 50, m).mean(axis=1)) / price

    ema12 = _smooth(p, 2.0 / 13.0)
    ema26 = _smooth(p, 2.0 / 27.0)
    macd = ema12 - ema26
    histogram = macd - _smooth(macd, 2.0 / 10.0)

    band = 4.0 * w20.std(axis=1, ddof=1)
    width = band / sma20
    position = _ratio(price - sma20, band)

    n = 60
    r60 = _windows(r, n, m)
    c = r60 - r60.mean(axis=1, keepdims=True)
    m2 = (c ** 2).mean(axis=1)
    m3 = (c ** 3).mean(axis=1)
    m4 = (c ** 4).mean(axis=1)
    skew = math.sqrt(n * (n - 1)) / (n - 2) * _ratio(m3, m2 ** 1.5)
    kurt = (n - 1) / ((n - 2) * (n - 3)) * ((n + 1) * (_ratio(m4, m2 ** 2) - 3.0) + 6.0)

    lagged = _windows(r[:-1], n, m)
    lc = lagged - lagged.mean(axis=1, keepdims=True)
    autocorr = _ratio((c * lc).sum(axis=1), np.sqrt((c ** 2).sum(axis=1) * (lc ** 2).sum(axis=1)))

    signs = np.sign(r20).mean(axis=1)
    time = np.arange(60.0) - 29.5
    slope = _windows(logp, 60, m) @ time / float(time @ time)

    return np.column_stack((
        *momentum,                                   # F1-F5
        mean20, std20, zscore, std5, std10,          # F6-F10
        _ratio(std5, std20), downside, drawdown,     # F11-F13
        rsi, stochastic, sma20, trend,               # F14-F17
        ema12[-m:], ema26[-m:],                      # F18a, F18b
        macd[-m:], histogram[-m:], width, position,  # F19-F22
        skew, kurt, autocorr, signs, slope,          # F23-F27
        np.abs(r[-m:]), high_vol,                    # F28, F31
    ))


def _scaling(train: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Mean and std of T. A constant feature gets an infinite scale, so it becomes 0."""
    scale = np.where(np.ptp(train, axis=0) > 0, train.std(axis=0, ddof=1), np.inf)
    return train.mean(axis=0), scale


def _design(z: np.ndarray) -> np.ndarray:
    return np.column_stack((np.ones(len(z)), z))


def _prob(z: np.ndarray) -> np.ndarray:
    return 1.0 / (1.0 + np.exp(-np.clip(z, -50.0, 50.0)))


def _fit(a: np.ndarray, y: np.ndarray) -> np.ndarray:
    """L2-penalised logistic regression by Newton's method; column 0 is the intercept."""
    beta = np.zeros(a.shape[1])
    if y.min() == y.max():
        beta[0] = 40.0 if y[0] > 0.5 else -40.0
        return beta
    penalty = np.full(a.shape[1], PENALTY)
    penalty[0] = 0.0
    ridge = np.diag(penalty)
    for _ in range(NEWTON_STEPS):
        p = _prob(a @ beta)
        gradient = a.T @ (p - y) + penalty * beta
        hessian = (a.T * (p * (1.0 - p))) @ a + ridge
        step = np.linalg.solve(hessian, gradient)
        beta = beta - step
        if np.abs(step).max() < TOLERANCE:
            break
    return beta


def _objective(
    a_train: np.ndarray, y_train: np.ndarray, a_valid: np.ndarray,
    ret_valid: np.ndarray, penalty_bias: float, columns: list[int],
) -> tuple[float, np.ndarray]:
    """J(S) on V, and the coefficients fitted on T."""
    beta = _fit(a_train[:, columns], y_train)
    s = np.sign(_prob(a_valid[:, columns] @ beta) - 0.5)
    net = s * ret_valid - COST * np.abs(np.diff(s, prepend=0.0))
    std = float(net.std(ddof=1))
    sharpe = float(net.mean()) / std * math.sqrt(ANNUALISE) if std > 0 else 0.0
    longs = int((s > 0).sum())
    shorts = int((s < 0).sum())
    bias = (longs - shorts) / (longs + shorts) if longs + shorts else 0.0
    return sharpe - penalty_bias * abs(bias), beta


def _search(
    a_train: np.ndarray, y_train: np.ndarray, a_valid: np.ndarray,
    ret_valid: np.ndarray, penalty_bias: float, key: tuple[int, ...],
) -> tuple[list[int], np.ndarray]:
    """Annealed swap search; returns the best design columns and their coefficients on T."""
    draw = iter(_uniforms(key, SUBSET_SIZE + 3 * ITERATIONS))
    order = list(range(1, N_FEATURES + 1))  # design columns; 0 is the intercept
    for j in range(SUBSET_SIZE):
        pick = j + int(next(draw) * (N_FEATURES - j))
        order[j], order[pick] = order[pick], order[j]
    chosen = order[:SUBSET_SIZE]
    others = order[SUBSET_SIZE:]

    current, beta = _objective(a_train, y_train, a_valid, ret_valid, penalty_bias, [0, *chosen])
    best, best_columns, best_beta = current, [0, *chosen], beta
    for i in range(ITERATIONS):
        out = int(next(draw) * SUBSET_SIZE)
        into = int(next(draw) * (N_FEATURES - SUBSET_SIZE))
        chance = next(draw)
        new_chosen = list(chosen)
        new_others = list(others)
        new_chosen[out], new_others[into] = others[into], chosen[out]
        value, beta = _objective(a_train, y_train, a_valid, ret_valid, penalty_bias, [0, *new_chosen])
        if value > best:
            best, best_columns, best_beta = value, [0, *new_chosen], beta
        if value >= current or chance < math.exp(-(current - value) / (START_TEMP * COOLING ** i)):
            chosen, others, current = new_chosen, new_others, value
    return best_columns, best_beta


def _block_score(
    x: np.ndarray, y: np.ndarray, ret: np.ndarray, penalty_bias: float, key: tuple[int, ...],
) -> float:
    """Average held-out MSE * (1 + D^1.5) over the five blocks for one lambda."""
    pair_index, position = key
    rows = np.arange(N_FIT)
    scores = []
    for block in range(N_BLOCKS):
        held = rows[block * N_VALID:(block + 1) * N_VALID]
        train = np.delete(rows, held)
        mean, scale = _scaling(x[train])
        a = _design((x - mean) / scale)
        columns, beta = _search(
            a[train], y[train], a[held], ret[held], penalty_bias, (pair_index, 1, block, position))
        p = _prob(a[held][:, columns] @ beta)
        mse = float(((p - y[held]) ** 2).mean())
        imbalance = abs(float((p > 0.5).mean()) - 0.5) / 0.5
        scores.append(mse * (1.0 + imbalance ** 1.5))
    return sum(scores) / N_BLOCKS


def _choose_lambda(p: np.ndarray, pair_index: int, grid: tuple[float, ...]) -> float:
    """Coarse then fine search on the first refit's 315 rows."""
    x = _features(p[:FIRST_REFIT], WARMUP)
    ret = np.diff(np.log(p[WARMUP:FIRST_REFIT + 1]))
    y = (ret > 0).astype(float)
    coarse = {value: _block_score(x, y, ret, value, (pair_index, i)) for i, value in enumerate(grid)}
    best = min(coarse, key=lambda value: (coarse[value], value))
    fine = {best: coarse[best]}
    for i, factor in enumerate((FINE_LOW, FINE_HIGH)):
        value = factor * best
        fine[value] = _block_score(x, y, ret, value, (pair_index, len(grid) + i))
    return min(fine, key=lambda value: (fine[value], value))


class Strategy(BaseStrategy):
    universe = [
        "AUD_USD", "EUR_USD", "GBP_USD", "NZD_USD", "USD_CAD", "USD_CHF", "USD_JPY",
        "AUD_CAD", "AUD_JPY", "EUR_AUD", "EUR_CHF", "EUR_GBP", "EUR_JPY", "GBP_JPY",
    ]
    rebalance = "D"
    lookback = FIRST_REFIT + 1
    expanding = True

    def __init__(self) -> None:
        # memo of pure results, keyed on the data they were computed from
        self._lambdas: dict[tuple[int, bytes], float] = {}
        self._models: dict[tuple[int, int, bytes], tuple[np.ndarray, np.ndarray, list[int], np.ndarray]] = {}

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {pair: 0.0 for pair in self.universe}
        t = len(prices) - 1
        if t < FIRST_REFIT:
            return target
        refit = (t - FIRST_REFIT) // REFIT_EVERY
        d = FIRST_REFIT + refit * REFIT_EVERY
        for index, pair in enumerate(self.universe):
            p = prices[pair].to_numpy(dtype=float)
            if not (np.isfinite(p).all() and (p > 0).all()):
                continue
            mean, scale, columns, beta = self._model(p, index, refit, d)
            a = _design((_features(p, t) - mean) / scale)
            probability = float(_prob(a[:, columns] @ beta)[0])
            target[pair] = float(np.sign(probability - 0.5)) / len(self.universe)
        return target

    def _model(
        self, p: np.ndarray, index: int, refit: int, d: int,
    ) -> tuple[np.ndarray, np.ndarray, list[int], np.ndarray]:
        """Scaling, chosen columns and coefficients of the model fitted at refit day d."""
        key = (index, refit, p[:d + 1].tobytes())
        if key not in self._models:
            start = d - N_FIT
            x = _features(p[:d], start)
            ret = np.diff(np.log(p[start:d + 1]))
            y = (ret > 0).astype(float)
            mean, scale = _scaling(x[:N_TRAIN])
            a = _design((x - mean) / scale)
            columns, _ = _search(
                a[:N_TRAIN], y[:N_TRAIN], a[N_TRAIN:], ret[N_TRAIN:],
                self._lambda(p, index), (index, 0, refit))
            self._models[key] = (mean, scale, columns, _fit(a[:, columns], y))
        return self._models[key]

    def _lambda(self, p: np.ndarray, index: int) -> float:
        key = (index, p[:FIRST_REFIT + 1].tobytes())
        if key not in self._lambdas:
            grid = COARSE_DOLLAR if "USD" in self.universe[index] else COARSE_CROSS
            self._lambdas[key] = _choose_lambda(p, index, grid)
        return self._lambdas[key]
