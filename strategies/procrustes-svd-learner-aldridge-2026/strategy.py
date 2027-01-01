"""Procrustes-SVD online reinforcement learner on SPY.

Paper: Aldridge, I. (2026), "Building AI Agents for Nonstationary Environments
in Finance and Beyond". arXiv:2612.30728

Rules (meta.json "rules", condensed only where the wording allows):
1. Trade SPY only. Decide on every NYSE session one minute before the close, so
   the order fills at the close. The position is the share of NAV held in SPY
   until the next decision.
2. Trend bit: 1 if the session's close (the price at the decision time) is above
   its 20-day exponential moving average of daily closes, including the current
   one (smoothing factor 2/21), else 0.
3. Volatility bit and state: Parkinson daily volatility
   sqrt(ln(High/Low)^2 / (4 ln 2)) from the session's high and low. The bit is 1
   if the current session's value exceeds the median of the values of the
   previous 60 sessions (current one excluded), else 0.
   s = 2 * trend bit + volatility bit (0 to 3).
4. Actions, in order: Flat (0), Half-Long (+0.5), Full-Long (+1.0), Short (-0.5).
   Reward for action a chosen on day t:
   r = w(a) * R(t+1) - 0.0002 * |w(a) - w(previous action)|, with R(t+1) SPY's
   close-to-close return on the next session. Discount factor 0.95.
5. Transition estimate: the most recent 120 completed transitions (state, action,
   next state), or all while fewer exist, counted in a 16 x 4 matrix (rows =
   (state, action), columns = next state). Add 0.1 to every cell and divide each
   row by its sum: P_hat.
6. SVD of P_hat, keep the two largest singular values and vectors, project each
   row of the rank-2 matrix onto the probability simplex (Euclidean): P_lr.
   Residual = P_hat - P_lr.
7. Alignment: A = current 4 x 2 right singular vectors, B = previous day's
   aligned basis. SVD A'B = P S Q', R = P Q'. U_aligned = U2 * R, new B = A * R.
   On the first day R is the identity.
8. Features for the current state s (30): one-hot of s (4); P_lr rows of the four
   actions in state s (16); the same rows of U_aligned times the diagonal matrix
   of the two singular values (8); 1/4 of the Frobenius norm of the whole
   residual (1); 1/2 of the Frobenius norm of the four residual rows of s (1).
9. Q(a) = w_a . features, all w_a starting at zero. With probability 0.10 take a
   uniformly drawn action; otherwise the largest Q, ties to the first in order.
   Draws come from a generator seeded by a fixed number and the calendar date.
10. Learning: once the next session's close is known,
    delta = r + 0.95 * max_a' Q(a', next features) - Q(a, that day's features);
    w_a = w_a + 0.18 * delta * features / (1 + |features|^2), chosen action only.
11. Each day, with data up to the decision only: compute the state; add the
    transition that just ended; rebuild the estimate, alignment and features;
    update the previous action's weights; then choose the current action.
    Learning is online from zero weights with no separate training period,
    replayed over the history available. Capital not in SPY stays in cash.

Implementation notes
* bar = "1Min", so that the current session's high, low and close include every
  minute up to the decision (a "1Day" bar would still be in progress and left
  out). Past sessions use their full-session high, low and close.
* lookback = 480 * 390 one-minute bars (about 480 sessions). The first session
  in the window may be cut off by the lookback, so it is dropped.
* The replay starts at the first session with 60 earlier Parkinson values; the
  EMA starts at the first close kept. The replay start moves with the window.
* While there are no transitions, P_hat is uniform (0.25 everywhere).
* The weight "before" the first action is 0.
* Random numbers: numpy's generators are not permitted by the engine, so a
  SplitMix64 generator seeded with 12345 and the date (yyyymmdd) is used. Each
  date's draws are the same whatever the replay start.
* The SPY weight is returned at every decision.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SESSIONS = 480
MINUTES_PER_SESSION = 390
EMA_ALPHA = 2.0 / 21.0
VOL_WINDOW = 60
ACTIONS = (0.0, 0.5, 1.0, -0.5)  # Flat, Half-Long, Full-Long, Short
N_STATES = 4
N_ACTIONS = len(ACTIONS)
N_FEATURES = 30
REWARD_COST = 0.0002
GAMMA = 0.95
STEP_SIZE = 0.18
EPSILON = 0.10
TRANSITIONS = 120
PRIOR_COUNT = 0.1
RANK = 2
SEED = 12345
MASK64 = (1 << 64) - 1


def _splitmix64(state: int) -> tuple[int, int]:
    """One SplitMix64 step: (next state, 64-bit output)."""
    state = (state + 0x9E3779B97F4A7C15) & MASK64
    z = state
    z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & MASK64
    z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & MASK64
    return state, z ^ (z >> 31)


def _draws(yyyymmdd: int) -> tuple[float, int]:
    """Uniform number in [0, 1) and uniform action index for one date."""
    state = SEED * 100_000_000 + yyyymmdd
    state, first = _splitmix64(state)
    state, second = _splitmix64(state)
    return (first >> 11) / float(1 << 53), second >> 62


def _daily_bars(prices: pd.DataFrame) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Per-session (yyyymmdd, high, low, close) from minute bars."""
    index = prices.index
    keys = np.asarray(index.year * 10000 + index.month * 100 + index.day, dtype=np.int64)
    starts = np.flatnonzero(np.concatenate(([True], keys[1:] != keys[:-1])))
    ends = np.append(starts[1:], len(keys)) - 1
    high = np.maximum.reduceat(prices["high"]["SPY"].to_numpy(dtype=float), starts)
    low = np.minimum.reduceat(prices["low"]["SPY"].to_numpy(dtype=float), starts)
    close = prices["close"]["SPY"].to_numpy(dtype=float)[ends]
    # Drop the first session, which the lookback may have cut off.
    return keys[starts][1:], high[1:], low[1:], close[1:]


def _states(high: np.ndarray, low: np.ndarray, close: np.ndarray) -> np.ndarray:
    ema = pd.Series(close).ewm(alpha=EMA_ALPHA, adjust=False).mean().to_numpy()
    parkinson = np.abs(np.log(high / low)) / math.sqrt(4.0 * math.log(2.0))
    median_before = pd.Series(parkinson).rolling(VOL_WINDOW).median().shift(1).to_numpy()
    trend = (close > ema).astype(int)
    volatile = (parkinson > median_before).astype(int)
    return 2 * trend + volatile


def _project_rows_to_simplex(matrix: np.ndarray) -> np.ndarray:
    """Euclidean projection of every row onto the probability simplex."""
    ordered = -np.sort(-matrix, axis=1)
    excess = np.cumsum(ordered, axis=1) - 1.0
    rank = np.arange(1, matrix.shape[1] + 1)
    rho = (ordered - excess / rank > 0.0).sum(axis=1)
    theta = excess[np.arange(matrix.shape[0]), rho - 1] / rho
    return np.maximum(matrix - theta[:, None], 0.0)


def _features(
    counts: np.ndarray, state: int, basis: np.ndarray | None
) -> tuple[np.ndarray, np.ndarray]:
    """The 30 features of ``state`` and the new aligned reference basis."""
    smoothed = counts + PRIOR_COUNT
    p_hat = smoothed / smoothed.sum(axis=1, keepdims=True)
    u, s, vt = np.linalg.svd(p_hat, full_matrices=False)
    u2 = u[:, :RANK]
    singular = s[:RANK]
    right = vt[:RANK].T
    p_lr = _project_rows_to_simplex((u2 * singular) @ vt[:RANK])
    residual = p_hat - p_lr

    if basis is None:
        rotation = np.eye(RANK)
    else:
        left, _, right_t = np.linalg.svd(right.T @ basis)
        rotation = left @ right_t
    u_aligned = u2 @ rotation
    new_basis = right @ rotation

    rows = slice(N_ACTIONS * state, N_ACTIONS * state + N_ACTIONS)
    one_hot = np.zeros(N_STATES)
    one_hot[state] = 1.0
    x = np.concatenate((
        one_hot,
        p_lr[rows].ravel(),
        (u_aligned[rows] * singular).ravel(),
        [0.25 * np.linalg.norm(residual), 0.5 * np.linalg.norm(residual[rows])],
    ))
    return x, new_basis


class Strategy(BaseStrategy):
    universe = ["SPY"]
    rebalance = "I"
    decision_times = ["close-1"]
    bar = "1Min"
    fields = ["high", "low", "close"]
    lookback = SESSIONS * MINUTES_PER_SESSION

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        dates, high, low, close = _daily_bars(prices)
        if len(close) <= VOL_WINDOW:
            return {"SPY": 0.0}
        states = _states(high, low, close)

        q_weights = np.zeros((N_ACTIONS, N_FEATURES))
        counts = np.zeros((N_STATES * N_ACTIONS, N_STATES))
        transitions: list[tuple[int, int]] = []
        basis: np.ndarray | None = None
        prev_x: np.ndarray | None = None
        prev_action = 0
        weight_before = 0.0  # weight of the action preceding prev_action

        for t in range(VOL_WINDOW, len(close)):
            state = int(states[t])
            if prev_x is not None:
                ended = (N_ACTIONS * int(states[t - 1]) + prev_action, state)
                transitions.append(ended)
                counts[ended] += 1.0
                if len(transitions) > TRANSITIONS:
                    counts[transitions[-TRANSITIONS - 1]] -= 1.0

            x, basis = _features(counts, state, basis)

            if prev_x is not None:
                held = ACTIONS[prev_action]
                session_return = float(close[t] / close[t - 1]) - 1.0
                reward = held * session_return - REWARD_COST * abs(held - weight_before)
                delta = (
                    reward
                    + GAMMA * float(np.max(q_weights @ x))
                    - float(q_weights[prev_action] @ prev_x)
                )
                q_weights[prev_action] += STEP_SIZE * delta * prev_x / (1.0 + float(prev_x @ prev_x))
                weight_before = held

            uniform, random_action = _draws(int(dates[t]))
            if uniform < EPSILON:
                action = random_action
            else:
                action = int(np.argmax(q_weights @ x))
            prev_x, prev_action = x, action

        return {"SPY": float(ACTIONS[prev_action])}
