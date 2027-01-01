"""Procrustes-SVD online reinforcement learner on Bitcoin.

Paper: Aldridge, I. (2026), "Building AI Agents for Nonstationary Environments
in Finance and Beyond", arXiv:2612.30728. https://arxiv.org/abs/2612.30728

WARNING: as specified, rules 9 and 10 leave the learner flat forever. With zero
initial weights, no exploration and ties going to flat, the first action is
flat, its reward is 0, the TD error is 0 and no weight ever changes. The
strategy therefore always returns a weight of 0. This is implemented as
written; meta.rules needs to change for the backtest to test anything.

Rules (meta.json "rules"):
1. Trade BTC-USD only. Once per UTC day, at the close (24:00 UTC), use that
   day's high H, low L and close C and all earlier days to set the position for
   the next day; the order fills one minute later.
2. Trend bit: 1 if C_t is above the 20-day exponential moving average of daily
   closes (span 20, recursive form), otherwise 0.
3. Volatility bit: Parkinson estimate sqrt(ln(H_t/L_t)^2 / (4 ln 2)). The bit
   is 1 if today's value exceeds the median of the values of the previous 60
   days (today excluded), otherwise 0. State s_t = 2*trend bit + volatility bit.
4. Four actions, each a target weight: flat (0), half long (+0.5), full long
   (+1) and short (-0.5). The rest of the capital stays in cash.
5. Reward for day t+1: r = w(a_t) * (C_{t+1}/C_t - 1)
   - 0.0002 * |w(a_t) - w(a_{t-1})| (used only inside the learning target).
6. Each day, build a 16x4 transition matrix (rows (state, action), columns next
   state) from the most recent 120 observed transitions (all available while
   fewer exist). Add 0.1 to every cell and normalise each row to sum to 1.
7. SVD of P, keep rank 2. Project each row of the rank-2 reconstruction onto
   the probability simplex (Euclidean) to get P_lr. Residual P_res = P - P_lr.
8. Align between days: A = today's first two right singular vectors, B = the
   previous day's aligned right basis, A'B = X S Y', R = X Y'. The aligned
   factors are U R and A R, and A R is the next reference. First day: A itself.
9. Features of state s (30): one-hot of s (4); rows of P_lr for (s, each
   action) (16); rows of (U R) * diag(sigma1, sigma2) for (s, each action) (8);
   0.25 * Frobenius norm of P_res (1); 0.5 * Frobenius norm of the four P_res
   rows of state s (1).
10. Q(s,a) = w_a . phi(s), weights start at zero. When day t+1 is observed,
    delta = r + 0.95 * max_a' w_a' . phi_{t+1}(s_{t+1}) - w_{a_t} . phi_t(s_t);
    w_{a_t} += 0.18 * delta * phi_t(s_t) / (1e-8 + ||phi_t(s_t)||^2).
11. After the update, take the action with the largest Q in today's state and
    hold its weight. No random exploration; ties go to the first of flat, half
    long, full long, short. Learning is online, replayed each day from zero
    weights over the available price history.

Implementation notes
* One daily bar per UTC day, decided at "close".
* The replay runs over the whole window (lookback = 700 days), starting at the
  first day with 60 earlier Parkinson values. The EMA starts at the window's
  first close.
* Row (s, a) of the transition matrix is 4*s + a.
* The position before the first action is 0.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "BTC-USD"
EMA_SPAN = 20
VOL_WINDOW = 60
ACTION_WEIGHTS = (0.0, 0.5, 1.0, -0.5)  # order is also the tie-break order
N_STATES = 4
N_ACTIONS = 4
N_FEATURES = 30
REWARD_COST = 0.0002
BUFFER_SIZE = 120
PRIOR_COUNT = 0.1
RANK = 2
GAMMA = 0.95
STEP_SIZE = 0.18
NORM_FLOOR = 1e-8
GLOBAL_RESIDUAL_SCALE = 0.25
LOCAL_RESIDUAL_SCALE = 0.5


def _project_to_simplex(rows: np.ndarray) -> np.ndarray:
    """Euclidean projection of each row onto the probability simplex."""
    ordered = -np.sort(-rows, axis=1)
    excess = np.cumsum(ordered, axis=1) - 1.0
    positions = np.arange(1, rows.shape[1] + 1)
    support = (ordered - excess / positions > 0.0).sum(axis=1)
    theta = excess[np.arange(rows.shape[0]), support - 1] / support
    return np.maximum(rows - theta[:, None], 0.0)


def _features(
    counts: np.ndarray, reference: np.ndarray | None
) -> tuple[np.ndarray, np.ndarray]:
    """Features of all four states (4 x 30) and the new aligned right basis."""
    matrix = counts + PRIOR_COUNT
    matrix = matrix / matrix.sum(axis=1, keepdims=True)

    u, sigma, vt = np.linalg.svd(matrix, full_matrices=False)
    u_top = u[:, :RANK]
    sigma_top = sigma[:RANK]
    right = vt[:RANK].T

    low_rank = _project_to_simplex((u_top * sigma_top) @ vt[:RANK])
    residual = matrix - low_rank

    if reference is None:
        rotation = np.eye(RANK)
    else:
        x, _, yt = np.linalg.svd(right.T @ reference)
        rotation = x @ yt

    global_size = GLOBAL_RESIDUAL_SCALE * np.linalg.norm(residual)
    local_size = LOCAL_RESIDUAL_SCALE * np.linalg.norm(
        residual.reshape(N_STATES, -1), axis=1
    )
    phi = np.hstack([
        np.eye(N_STATES),
        low_rank.reshape(N_STATES, -1),
        ((u_top @ rotation) * sigma_top).reshape(N_STATES, -1),
        np.full((N_STATES, 1), global_size),
        local_size[:, None],
    ])
    return phi, right @ rotation


class Strategy(BaseStrategy):
    universe = ["BTC-USD"]
    rebalance = "I"
    decision_times = ["close"]
    bar = "1Day"
    fields = ["high", "low", "close"]
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close_series = prices["close"][TICKER]
        close = close_series.to_numpy(dtype=float)
        if len(close) <= VOL_WINDOW:
            return {TICKER: 0.0}

        high = prices["high"][TICKER].to_numpy(dtype=float)
        low = prices["low"][TICKER].to_numpy(dtype=float)
        ema = close_series.ewm(span=EMA_SPAN, adjust=False).mean().to_numpy()
        parkinson = np.sqrt(np.log(high / low) ** 2 / (4.0 * np.log(2.0)))
        median = pd.Series(parkinson).rolling(VOL_WINDOW).median().shift(1).to_numpy()
        states = 2 * (close > ema).astype(int) + (parkinson > median).astype(int)

        q_weights = np.zeros((N_ACTIONS, N_FEATURES))
        counts = np.zeros((N_STATES * N_ACTIONS, N_STATES))
        transitions: list[tuple[int, int]] = []
        reference: np.ndarray | None = None
        prev_state = 0
        prev_action: int | None = None
        prev_phi = np.zeros(N_FEATURES)
        position_before = 0.0  # weight held before the previous action

        for t in range(VOL_WINDOW, len(close)):
            state = int(states[t])

            if prev_action is not None:
                transition = (N_ACTIONS * prev_state + prev_action, state)
                transitions.append(transition)
                counts[transition] += 1.0
                if len(transitions) > BUFFER_SIZE:
                    counts[transitions.pop(0)] -= 1.0

            phi, reference = _features(counts, reference)

            if prev_action is not None:
                held = ACTION_WEIGHTS[prev_action]
                reward = (
                    held * (close[t] / close[t - 1] - 1.0)
                    - REWARD_COST * abs(held - position_before)
                )
                delta = (
                    reward
                    + GAMMA * np.max(q_weights @ phi[state])
                    - q_weights[prev_action] @ prev_phi
                )
                q_weights[prev_action] += (
                    STEP_SIZE * delta * prev_phi
                    / (NORM_FLOOR + prev_phi @ prev_phi)
                )
                position_before = held

            prev_action = int(np.argmax(q_weights @ phi[state]))
            prev_state = state
            prev_phi = phi[state]

        return {TICKER: float(ACTION_WEIGHTS[prev_action])}
