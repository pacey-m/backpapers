"""Procrustes-SVD online reinforcement learner on SPY.

Paper: Aldridge, I. (2026), "Building AI Agents for Nonstationary Environments
in Finance and Beyond", arXiv:2612.30728. https://arxiv.org/abs/2612.30728

Rules (meta.json "rules"):
1. Trade SPY only. Each session, after its close, choose a target weight in SPY
   for the next holding period, using only data up to that close. Capital not in
   SPY stays in cash.
2. Trend bit: 1 if the adjusted close is above its 20-day exponential moving
   average, otherwise 0. Smoothing factor 2/21, recursive form, started at the
   first available price.
3. Volatility bit: Parkinson estimate sqrt(ln(High/Low)^2 / (4 ln 2)) each day.
   The bit is 1 if today's value is above the median of the values on the
   previous 60 sessions (today excluded), otherwise 0. State s = 2*trend +
   volatility.
4. Actions, in this order: Flat (0), Half-Long (+0.5), Full-Long (+1), Short
   (-0.5).
5. Learning is online and starts at the close of 29 March 2018; hold cash before
   that. The four weight vectors (30 numbers each) start at zero, are never
   reset or retrained, and are updated only once the next day's return is known.
6. Transition estimate: on day t, first add (state t-1, action t-1, state t).
   Take the most recent 120 transitions (all while fewer). Count next states for
   each of the 16 (state, action) pairs, add 0.1 to every count and normalise
   each row, giving a 16x4 matrix P.
7. SVD of P, keep the two largest singular values. Project each row of the
   rank-2 matrix onto the probability simplex (Euclidean) to get L. E = P - L.
8. Alignment: V = two leading right singular vectors, B = previous day's aligned
   basis. SVD V'B = A S C', R = A C'. U~ = U R, V~ = V R; V~ is the next B. On the
   first day R is the identity.
9. Features for state s (30): one-hot of s (4); the 16 entries of L in the four
   rows of s; the 8 entries of U~ diag(sigma1, sigma2) in those rows; (1/4) *
   Frobenius norm of E; (1/2) * Frobenius norm of the four rows of E of s.
10. Q(s, a) = weights of a . features. With probability 0.10 take a uniformly
    random action, otherwise the largest Q (ties to the first). Seed 0.
11. Reward (learner only): r = w(a t-1) * SPY return t-1 to t - 0.0002 *
    |w(a t-1) - w(a t-2)|, the weight before the first decision being 0.
12. Update before today's action: delta = r + 0.95 * max_a Q_t(s_t, a) -
    weights(a t-1) . features(t-1). Add 0.18 * delta * features(t-1) /
    |features(t-1)|^2 to the weights of action t-1.

Implementation notes
* Row of P is 4*state + action; columns are the next states 0..3.
* expanding = True: the moving average starts at the first price of the history,
  and the learner needs every session since 29 March 2018.
* No state is kept between calls: each call replays the learner from its first
  day. Features are computed once per replayed day and carried to the next.
* Random draws: the MT19937 stream of a seed-0 legacy NumPy RandomState, written
  out here because np.random is not allowed. Each learning day always uses one
  uniform double (two 32-bit words) and one integer in 0..3 (one word), counted
  from 29 March 2018, whether or not it explores.
* The unrotated diagonal of singular values multiplies the rotated U~, as in the
  rules. On the first day P is all 0.25 and the second singular value is about 0.
* The 0.0002 in the reward is a learning signal, not a backtest cost.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

LEARNING_START = pd.Timestamp("2018-03-29")
EMA_ALPHA = 2.0 / 21.0
VOL_WINDOW = 60
ACTION_WEIGHTS = (0.0, 0.5, 1.0, -0.5)  # Flat, Half-Long, Full-Long, Short
N_STATES = 4
N_ACTIONS = 4
N_FEATURES = 30
TRANSITIONS = 120
PRIOR_COUNT = 0.1
RANK = 2
EPSILON = 0.10
GAMMA = 0.95
STEP = 0.18
REWARD_COST = 0.0002
SEED = 0
MAX_DAYS = 20_000  # learning days for which draws are prepared

ROWS = np.arange(N_STATES * N_ACTIONS)
RANKS = np.arange(1, N_STATES + 1)


def _mt19937_words(seed: int, count: int) -> list[int]:
    """The first ``count`` 32-bit outputs of MT19937 seeded with ``seed``."""
    key = []
    value = seed & 0xFFFFFFFF
    for position in range(624):
        key.append(value)
        value = (1812433253 * (value ^ (value >> 30)) + position + 1) & 0xFFFFFFFF
    words: list[int] = []
    while len(words) < count:
        for i in range(624):
            y = (key[i] & 0x80000000) | (key[(i + 1) % 624] & 0x7FFFFFFF)
            key[i] = key[(i + 397) % 624] ^ (y >> 1) ^ (0x9908B0DF if y & 1 else 0)
        for y in key:
            y ^= y >> 11
            y ^= (y << 7) & 0x9D2C5680
            y ^= (y << 15) & 0xEFC60000
            y ^= y >> 18
            words.append(y)
    return words[:count]


WORDS = _mt19937_words(SEED, 3 * MAX_DAYS)
UNIFORM_DRAWS = tuple(
    ((a >> 5) * 67108864 + (b >> 6)) / 9007199254740992 for a, b in zip(WORDS[0::3], WORDS[1::3])
)
ACTION_DRAWS = tuple(word & 3 for word in WORDS[2::3])


def _states(close: np.ndarray, high: np.ndarray, low: np.ndarray) -> np.ndarray:
    """Market state 2*trend + volatility for every session of the history."""
    ema = pd.Series(close).ewm(alpha=EMA_ALPHA, adjust=False).mean().to_numpy()
    parkinson = np.sqrt(np.log(high / low) ** 2 / (4.0 * math.log(2.0)))
    median = pd.Series(parkinson).shift(1).rolling(VOL_WINDOW).median().to_numpy()
    return 2 * (close > ema).astype(int) + (parkinson > median).astype(int)


def _project_rows_to_simplex(matrix: np.ndarray) -> np.ndarray:
    """Euclidean projection of each row onto the probability simplex."""
    ordered = -np.sort(-matrix, axis=1)
    excess = np.cumsum(ordered, axis=1) - 1.0
    support = (ordered - excess / RANKS > 0.0).sum(axis=1)
    threshold = excess[ROWS, support - 1] / support
    return np.maximum(matrix - threshold[:, None], 0.0)


def _features(counts: np.ndarray, state: int, basis: np.ndarray | None) -> tuple[np.ndarray, np.ndarray]:
    """Today's 30 features and the aligned right basis to carry to the next day."""
    smoothed = counts + PRIOR_COUNT
    p = smoothed / smoothed.sum(axis=1, keepdims=True)
    u, sigma, vt = np.linalg.svd(p, full_matrices=False)
    u, sigma, vt = u[:, :RANK], sigma[:RANK], vt[:RANK]
    low_rank = _project_rows_to_simplex((u * sigma) @ vt)
    residual = p - low_rank

    v = vt.T
    if basis is None:
        rotation = np.eye(RANK)
    else:
        a, _, ct = np.linalg.svd(v.T @ basis)
        rotation = a @ ct

    rows = slice(N_ACTIONS * state, N_ACTIONS * state + N_ACTIONS)
    local = residual[rows]
    x = np.zeros(N_FEATURES)
    x[state] = 1.0
    x[4:20] = low_rank[rows].ravel()
    x[20:28] = ((u @ rotation) * sigma)[rows].ravel()
    x[28] = 0.25 * math.sqrt(float(np.vdot(residual, residual)))
    x[29] = 0.5 * math.sqrt(float(np.vdot(local, local)))
    return x, v @ rotation


def _replay(states: list[int], returns: list[float]) -> int:
    """Run the learner over every learning day and return the last day's action."""
    q_weights = np.zeros((N_ACTIONS, N_FEATURES))
    counts = np.zeros((N_STATES * N_ACTIONS, N_STATES))
    history: list[tuple[int, int]] = []  # (row of P, next state)
    basis: np.ndarray | None = None
    previous_x = np.zeros(N_FEATURES)
    action = 0
    weight_before = 0.0  # weight of the action of day t-2

    for day, state in enumerate(states):
        if day > 0:
            history.append((N_ACTIONS * states[day - 1] + action, state))
            counts[history[-1]] += 1.0
            if len(history) > TRANSITIONS:
                counts[history[-1 - TRANSITIONS]] -= 1.0

        x, basis = _features(counts, state, basis)

        if day > 0:
            held = ACTION_WEIGHTS[action]
            reward = held * returns[day] - REWARD_COST * abs(held - weight_before)
            target = reward + GAMMA * float((q_weights @ x).max())
            delta = target - float(q_weights[action] @ previous_x)
            q_weights[action] += STEP * delta * previous_x / float(previous_x @ previous_x)
            weight_before = held

        if UNIFORM_DRAWS[day] < EPSILON:
            action = ACTION_DRAWS[day]
        else:
            action = int(np.argmax(q_weights @ x))
        previous_x = x

    return action


class Strategy(BaseStrategy):
    universe = ["SPY"]
    rebalance = "D"
    lookback = VOL_WINDOW + 1
    expanding = True
    fields = ["high", "low"]

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        first = int(prices.index.searchsorted(LEARNING_START))
        if first >= len(prices):
            return {"SPY": 0.0}
        close = prices["SPY"].to_numpy(dtype=float)
        high = ctx.bars["high"]["SPY"].to_numpy(dtype=float)
        low = ctx.bars["low"]["SPY"].to_numpy(dtype=float)
        returns = np.zeros(len(close))
        returns[1:] = close[1:] / close[:-1] - 1.0
        states = _states(close, high, low)
        action = _replay(states[first:].tolist(), returns[first:].tolist())
        return {"SPY": ACTION_WEIGHTS[action]}
