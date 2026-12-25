"""Neural-network long-short selection across futures markets.

Paper: Drobetz, W. and Otto, T. (2021), "Empirical asset pricing via machine
learning: evidence from the European stock market", Journal of Asset
Management. doi:10.1057/s41260-021-00237-x
(Implemented from the abstract only; applying it to futures is a transfer of
the idea. See meta.json "replication".)

Rules (meta.json "rules"):
1. Universe: the 26 futures listed in instruments. Decide on the last session of
   each month. All prices are the engine's back-adjusted daily closes,
   forward-filled over gaps; only ratios and returns are used.
2. For a market at a month-end s, with P the close and offsets counted in
   sessions, compute seven features: (1) P[s]/P[s-21]-1; (2) P[s-21]/P[s-126]-1;
   (3) P[s-126]/P[s-252]-1; (4) P[s] divided by the highest close over sessions
   s-251 to s; (5) standard deviation of daily returns over the last 21
   sessions; (6) standard deviation of daily returns over the last 252 sessions;
   (7) largest daily return over the last 21 sessions. A market is eligible at s
   only if it has all 253 closes from s-252 to s.
3. At each month-end, turn each feature into its cross-sectional rank among the
   eligible markets, rescaled linearly to run from -1 (lowest) to +1 (highest),
   with average ranks for ties.
4. Training target for market i at month-end s: its return from s to the next
   month-end, divided by (feature 6 in raw units times the square root of 21),
   minus the mean of this quantity across markets at s. Then divide all training
   targets by their pooled standard deviation.
5. Training set at decision date t: all market observations from every earlier
   month-end s in the available price window (up to about 700 sessions) that has
   252 sessions of history and whose next month-end is no later than t. If there
   are fewer than 12 such month-ends, hold no positions.
6. Model: a feed-forward network with 7 inputs, hidden layers of 32, 16 and 8
   units with ReLU activation and one linear output. Loss is the mean squared
   error plus 0.001 times the sum of squared weights (biases not penalised). Fit
   with full-batch Adam, learning rate 0.01, 100 iterations.
7. Train an ensemble of 10 such networks with fixed random seeds 0 to 9 and
   average their outputs. Retrain from scratch at every month-end.
8. Forecast each market that is eligible at t from its ranked features at t.
   With n eligible markets, let k = floor(n/5) (5 when all 26 are eligible).
9. Go long the k markets with the highest forecasts, each with weight +1/k, and
   short the k with the lowest forecasts, each with weight -1/k (100% long and
   100% short notional). All other markets have weight 0. Hold until the next
   month-end.

Implementation notes
* A month-end is the last session of a calendar month in the window. The
  decision date counts as one only if ctx.is_month_end. At the engine's forced
  initial decision (not a month-end) the forecast uses features at t, and no
  training target ends at t.
* Daily returns are simple returns; standard deviations use ddof=1. A market
  with a non-positive close in its 253-session window, or with zero 252-session
  volatility, is ineligible.
* A month-end with fewer than 2 eligible markets cannot be ranked and gives no
  training observations (it does not count towards the 12).
* Initial weights are normal with standard deviation sqrt(2/fan_in), biases
  zero. The engine does not allow numpy's random module, so the seeded draws are
  computed here: MT19937 with the polar method, following the algorithm of
  numpy's legacy RandomState(seed). They are fully deterministic.
* The 10 networks are trained side by side as stacked arrays. They share no
  parameters, and Adam works element by element, so this is the same as training
  them one at a time.
* Forecast ties follow the order of the instruments list (one stable sort from
  highest to lowest; longs from the top, shorts from the bottom).
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

HISTORY = 252
SHORT_WINDOW = 21
MID_WINDOW = 126
MIN_TRAIN_MONTHS = 12
TARGET_HORIZON = 21
LAYERS = (7, 32, 16, 8, 1)
L2_PENALTY = 0.001
LEARNING_RATE = 0.01
ITERATIONS = 100
BETA1 = 0.9
BETA2 = 0.999
EPSILON = 1e-8
SEEDS = tuple(range(10))
QUANTILES = 5

MT_SIZE = 624
MT_SHIFT = 397


def _mt_block(state: list[int]) -> list[int]:
    """Advance the MT19937 state (a local list) and return 624 tempered words."""
    for i in range(MT_SIZE):
        y = (state[i] & 0x80000000) | (state[(i + 1) % MT_SIZE] & 0x7FFFFFFF)
        x = state[(i + MT_SHIFT) % MT_SIZE] ^ (y >> 1)
        if y & 1:
            x ^= 0x9908B0DF
        state[i] = x
    words = []
    for y in state:
        y ^= y >> 11
        y ^= (y << 7) & 0x9D2C5680
        y ^= (y << 15) & 0xEFC60000
        y ^= y >> 18
        words.append(y)
    return words


def _standard_normals(seed: int, count: int) -> np.ndarray:
    """``count`` standard normal draws from a fixed seed (polar method)."""
    state = [seed]
    for i in range(1, MT_SIZE):
        previous = state[-1]
        state.append((1812433253 * (previous ^ (previous >> 30)) + i) & 0xFFFFFFFF)

    words: list[int] = []
    position = 0
    draws: list[float] = []
    while len(draws) < count:
        if position == len(words):
            words = _mt_block(state)
            position = 0
        a, b, c, d = words[position:position + 4]
        position += 4
        x1 = 2.0 * (((a >> 5) * 67108864 + (b >> 6)) / 9007199254740992) - 1.0
        x2 = 2.0 * (((c >> 5) * 67108864 + (d >> 6)) / 9007199254740992) - 1.0
        r2 = x1 * x1 + x2 * x2
        if 0.0 < r2 < 1.0:
            factor = math.sqrt(-2.0 * math.log(r2) / r2)
            draws.extend((factor * x2, factor * x1))
    return np.array(draws[:count])


def _initial_parameters() -> tuple[list[np.ndarray], list[np.ndarray]]:
    """Stacked starting weights and biases, one slice per seed."""
    shapes = list(zip(LAYERS[:-1], LAYERS[1:]))
    total = sum(fan_in * fan_out for fan_in, fan_out in shapes)
    draws = np.stack([_standard_normals(seed, total) for seed in SEEDS])

    weights, biases = [], []
    start = 0
    for fan_in, fan_out in shapes:
        size = fan_in * fan_out
        block = draws[:, start:start + size].reshape(len(SEEDS), fan_in, fan_out)
        weights.append(block * math.sqrt(2.0 / fan_in))
        biases.append(np.zeros((len(SEEDS), 1, fan_out)))
        start += size
    return weights, biases


def _forward(weights: list[np.ndarray], biases: list[np.ndarray],
             x: np.ndarray) -> list[np.ndarray]:
    """Activations of every layer for all networks (input first, output last)."""
    activations = [np.broadcast_to(x, (len(SEEDS),) + x.shape)]
    for layer, (w, b) in enumerate(zip(weights, biases)):
        z = activations[-1] @ w + b
        if layer < len(weights) - 1:
            z = np.maximum(z, 0.0)
        activations.append(z)
    return activations


def _fit_predict(x_train: np.ndarray, y_train: np.ndarray, x_new: np.ndarray) -> np.ndarray:
    """Train the ensemble with full-batch Adam and return its average forecast."""
    weights, biases = _initial_parameters()
    depth = len(weights)
    params = weights + biases
    first = [np.zeros_like(p) for p in params]
    second = [np.zeros_like(p) for p in params]
    target = y_train[None, :, None]

    for step in range(1, ITERATIONS + 1):
        w, b = params[:depth], params[depth:]
        activations = _forward(w, b, x_train)
        delta = 2.0 * (activations[-1] - target) / len(y_train)
        grad_w: list[np.ndarray] = [np.empty(0)] * depth
        grad_b: list[np.ndarray] = [np.empty(0)] * depth
        for layer in range(depth - 1, -1, -1):
            grad_w[layer] = (activations[layer].transpose(0, 2, 1) @ delta
                             + 2.0 * L2_PENALTY * w[layer])
            grad_b[layer] = delta.sum(axis=1, keepdims=True)
            if layer > 0:
                delta = (delta @ w[layer].transpose(0, 2, 1)) * (activations[layer] > 0.0)

        for i, grad in enumerate(grad_w + grad_b):
            first[i] = BETA1 * first[i] + (1.0 - BETA1) * grad
            second[i] = BETA2 * second[i] + (1.0 - BETA2) * grad ** 2
            first_hat = first[i] / (1.0 - BETA1 ** step)
            second_hat = second[i] / (1.0 - BETA2 ** step)
            params[i] = params[i] - LEARNING_RATE * first_hat / (np.sqrt(second_hat) + EPSILON)

    output = _forward(params[:depth], params[depth:], x_new)[-1]
    return output[:, :, 0].mean(axis=0)


def _features(close: np.ndarray, s: int) -> tuple[np.ndarray, np.ndarray]:
    """Eligible column numbers at row ``s`` and their seven raw features."""
    window = close[s - HISTORY:s + 1]
    complete = np.flatnonzero(np.all(np.isfinite(window) & (window > 0.0), axis=0))
    p = window[:, complete]
    returns = p[1:] / p[:-1] - 1.0
    recent = returns[-SHORT_WINDOW:]
    at_s = p[-1]
    at_short = p[-1 - SHORT_WINDOW]
    at_mid = p[-1 - MID_WINDOW]
    raw = np.column_stack([
        at_s / at_short - 1.0,
        at_short / at_mid - 1.0,
        at_mid / p[0] - 1.0,
        at_s / p[1:].max(axis=0),
        recent.std(axis=0, ddof=1),
        returns.std(axis=0, ddof=1),
        recent.max(axis=0),
    ])
    valid = np.isfinite(raw[:, 5]) & (raw[:, 5] > 0.0)
    return complete[valid], raw[valid]


def _rank_scale(raw: np.ndarray) -> np.ndarray:
    """Cross-sectional ranks of each feature, rescaled to run from -1 to +1."""
    ranks = pd.DataFrame(raw).rank(axis=0, method="average").to_numpy()
    return 2.0 * (ranks - 1.0) / (len(raw) - 1) - 1.0


class Strategy(BaseStrategy):
    universe = [
        "ES=F", "NQ=F", "YM=F",
        "ZT=F", "ZF=F", "ZN=F", "ZB=F",
        "CL=F", "NG=F", "RB=F", "HO=F",
        "GC=F", "SI=F", "HG=F", "PL=F",
        "ZC=F", "ZS=F", "ZW=F",
        "LE=F", "HE=F",
        "6E=F", "6J=F", "6B=F", "6A=F", "6C=F", "6S=F",
    ]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {ticker: 0.0 for ticker in self.universe}
        close = prices[self.universe].ffill().to_numpy(dtype=float)
        last = len(close) - 1

        months = prices.index.to_period("M")
        month_ends = np.flatnonzero(months[:-1] != months[1:]).tolist()
        if ctx.is_month_end:
            month_ends.append(last)

        inputs: list[np.ndarray] = []
        targets: list[np.ndarray] = []
        for s, following in zip(month_ends[:-1], month_ends[1:]):
            if s < HISTORY:
                continue
            columns, raw = _features(close, s)
            if len(columns) < 2:
                continue
            forward = close[following, columns] / close[s, columns] - 1.0
            scaled = forward / (raw[:, 5] * math.sqrt(TARGET_HORIZON))
            inputs.append(_rank_scale(raw))
            targets.append(scaled - scaled.mean())

        if len(targets) < MIN_TRAIN_MONTHS or last < HISTORY:
            return flat

        columns, raw = _features(close, last)
        k = len(columns) // QUANTILES
        if k < 1:
            return flat

        y_train = np.concatenate(targets)
        spread = float(y_train.std(ddof=1))
        if not math.isfinite(spread) or spread <= 0.0:
            return flat

        forecast = _fit_predict(np.vstack(inputs), y_train / spread, _rank_scale(raw))
        if not np.all(np.isfinite(forecast)):
            return flat

        order = columns[np.argsort(-forecast, kind="stable")]
        result = dict(flat)
        for column in order[:k]:
            result[self.universe[column]] = 1.0 / k
        for column in order[-k:]:
            result[self.universe[column]] = -1.0 / k
        return result
