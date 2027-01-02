"""Procrustes-SVD online Q-learner on Bitcoin.

Paper: Aldridge, I. (2026), "Building AI Agents for Nonstationary Environments
in Finance and Beyond", arXiv:2612.30728. https://arxiv.org/abs/2612.30728

Rules (meta.json "rules"):
1. BTC-USD, one decision per UTC day t at 23:59 (close-1), filled one minute
   later at the day's close and held to the close of t+1. Each day's High, Low
   and Close, past days included, come from the 1-minute bars of that day
   available at 23:59.
2. b_trend = 1 if C_t is above the 20-day EMA of daily closes including t
   (smoothing 2/21, recursive, started on 2021-01-01), else 0.
3. sigma_t = sqrt(ln(High_t/Low_t)^2 / (4 ln 2)). b_vol = 1 if sigma_t is above
   the median sigma of the 60 days before t (t excluded), else 0.
4. s_t = 2*b_trend + b_vol. Actions, in order: Flat (0), Half-Long (+0.5),
   Full-Long (+1.0), Short (-0.5), as a fraction of NAV in BTC-USD.
5. Reward at t: r_t = w(a_{t-1}) * (C_t/C_{t-1} - 1)
   - 0.0002 * |w(a_{t-1}) - w(a_{t-2})|. The position before the first decision
   is 0.
6. Add the transition (s_{t-1}, a_{t-1}, s_t) and keep the latest 120. Count
   next states for the 16 (state, action) rows, add 0.1 to every cell and
   normalise each row: P_hat (16x4).
7. SVD of P_hat, keep 2 singular values, project each row of the rank-2 matrix
   onto the probability simplex: P_lr. P_res = P_hat - P_lr.
8. Alignment: A = current 16x2 U, V = 4x2 right singular vectors,
   V^T B = P S Q^T with B the previous aligned right basis, R = P Q^T,
   U~ = A R, V~ = V R, and V~ becomes B. On the first day R = I.
9. Features of state s (30): one-hot of s (4); P_lr rows of s for all actions
   (16); the same rows of U~ diag(sigma_1, sigma_2) (8);
   rho_glob = ||P_res||_F / 4; rho_loc = ||P_res rows of s||_F / 2.
10. Q(s,a) = w_a . phi(s), weights start at zero.
    delta = r_t + 0.95 max_a' Q_t(s_t, a') - w_{a_{t-1}} . phi_{t-1}(s_{t-1});
    w_{a_{t-1}} += 0.18 delta phi_{t-1}(s_{t-1}) / ||phi_{t-1}(s_{t-1})||^2.
11. After the update: with probability 0.10 a uniformly random action, otherwise
    the largest Q(s_t, a), ties to the first in the order of rule 4. Fixed seed.
12. No training period: the learner starts empty with its first decision on
    2022-01-01 and updates every day without resets. The position is zero before.

Implementation notes
* No state is kept between calls: every decision replays the learner from
  2022-01-01 on the daily bars rebuilt from the 1-minute window.
* A day's bar uses the 1-minute bars ending 00:01 to 23:59. The bar ending at
  24:00 is dropped for every day. A day with no minute data is skipped, and a
  decision on such a day changes nothing.
* The random draws come from a SplitMix64 hash of the fixed seed and the date
  (one uniform, then one integer in 0..3), so they repeat exactly.
* The target weight is sent every day, so the position is held at that fraction
  of NAV (a half position is trimmed back after it drifts).
* The first day's right singular vectors (and their left partners) are signed so
  that the largest-magnitude entry is positive.
* "The 60 days before t" means the previous 60 days that have data. A missing or
  non-positive High or Low gives b_vol = 0.
* lookback = 2200 days of minutes. Minute data starts on 2017-12-01, so the
  reported backtest starts around 2023-12-10, not on 2022-01-01; the learner
  itself still starts on 2022-01-01.
* Limit of the fixed window: it reaches back to 2021-01-01 until early January
  2027. After that the EMA starts on the first day in the window, which has a
  negligible effect on the states from 2022 while that start is well before
  2022. From about November 2027 the volatility median's warm-up is cut short,
  and from about January 2028 the replay would start later than 2022-01-01,
  which departs from rule 12.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "BTC-USD"
EMA_START = pd.Timestamp("2021-01-01")
LEARNER_START = pd.Timestamp("2022-01-01").toordinal()
EPOCH_ORDINAL = pd.Timestamp("1970-01-01").toordinal()
MINUTES_PER_DAY = 1440
WINDOW_DAYS = 2200

EMA_ALPHA = 2.0 / 21.0
VOL_DAYS = 60
ACTIONS = (0.0, 0.5, 1.0, -0.5)  # Flat, Half-Long, Full-Long, Short
REWARD_COST = 0.0002
MEMORY = 120
SMOOTHING = 0.1
RANK = 2
GAMMA = 0.95
STEP = 0.18
EXPLORE = 0.10
SEED = 100
N_FEATURES = 30
MASK64 = (1 << 64) - 1


def splitmix64(x: int) -> int:
    z = (x + 0x9E3779B97F4A7C15) & MASK64
    z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & MASK64
    z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & MASK64
    return z ^ (z >> 31)


def draws(ordinal: int) -> tuple[float, int]:
    """One uniform in [0, 1) and one integer in 0..3, fixed by the seed and date."""
    first = splitmix64(splitmix64(SEED) + ordinal)
    second = splitmix64(first)
    return (first >> 11) / float(1 << 53), second >> 62


def project_simplex(rows: np.ndarray) -> np.ndarray:
    """Euclidean projection of each row onto the probability simplex."""
    ordered = -np.sort(-rows, axis=1)
    excess = np.cumsum(ordered, axis=1) - 1.0
    counts = np.arange(1, rows.shape[1] + 1)
    rho = (ordered - excess / counts > 0.0).sum(axis=1)
    theta = excess[np.arange(rows.shape[0]), rho - 1] / rho
    return np.maximum(rows - theta[:, None], 0.0)


def daily_bars(prices: pd.DataFrame) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """(date ordinal, high, low, close) per UTC day, from bars ending by 23:59."""
    index = prices.index
    if index.tz is not None:
        index = index.tz_localize(None)
    first = index.searchsorted(EMA_START, side="right")
    minutes = index.values[first:].astype("datetime64[m]").astype(np.int64)
    high = prices["high"][TICKER].to_numpy(dtype=float)[first:]
    low = prices["low"][TICKER].to_numpy(dtype=float)[first:]
    close = prices["close"][TICKER].to_numpy(dtype=float)[first:]

    keep = (minutes % MINUTES_PER_DAY != 0) & np.isfinite(close)
    day = minutes[keep] // MINUTES_PER_DAY
    if day.size == 0:
        empty = np.empty(0)
        return day, empty, empty, empty
    starts = np.flatnonzero(np.r_[True, day[1:] != day[:-1]])
    ends = np.r_[starts[1:], day.size] - 1
    return (
        day[starts] + EPOCH_ORDINAL,
        np.fmax.reduceat(high[keep], starts),
        np.fmin.reduceat(low[keep], starts),
        close[keep][ends],
    )


def market_states(high: np.ndarray, low: np.ndarray, close: np.ndarray) -> np.ndarray:
    """s_t = 2*b_trend + b_vol for every day."""
    ema = np.empty(close.size)
    level = float(close[0])
    for i, value in enumerate(close.tolist()):
        level += EMA_ALPHA * (value - level)
        ema[i] = level

    sigma = np.full(close.size, np.nan)
    valid = (high > 0.0) & (low > 0.0)
    sigma[valid] = np.abs(np.log(high[valid] / low[valid])) / math.sqrt(4.0 * math.log(2.0))
    median = pd.Series(sigma).rolling(VOL_DAYS, min_periods=1).median().shift(1).to_numpy()

    return 2 * (close > ema).astype(int) + (sigma > median).astype(int)


def replay(ordinals: np.ndarray, states: np.ndarray, close: np.ndarray) -> int:
    """Run the learner from its first day to the last day given; return the last action."""
    q = np.zeros((len(ACTIONS), N_FEATURES))
    counts = np.zeros((16, 4))
    transitions: list[tuple[int, int]] = []
    one_hot = np.eye(4)
    basis = None
    prev_state = 0
    prev_action = None
    prev_phi = None
    weight_before = 0.0
    action = 0

    for i in range(int(np.searchsorted(ordinals, LEARNER_START)), ordinals.size):
        state = int(states[i])

        # Transition memory.
        if prev_action is not None:
            transitions.append((prev_state * 4 + prev_action, state))
            counts[transitions[-1]] += 1.0
            if len(transitions) > MEMORY:
                counts[transitions[-MEMORY - 1]] -= 1.0
        smoothed = counts + SMOOTHING
        p_hat = smoothed / smoothed.sum(axis=1, keepdims=True)

        # Low-rank part, residual and alignment.
        u, singular, vt = np.linalg.svd(p_hat, full_matrices=False)
        left = u[:, :RANK]
        values = singular[:RANK]
        right = vt[:RANK].T
        if basis is None:
            largest = right[np.argmax(np.abs(right), axis=0), np.arange(RANK)]
            signs = np.where(largest < 0.0, -1.0, 1.0)
            left = left * signs
            right = right * signs
        p_lr = project_simplex((left * values) @ right.T)
        residual = p_hat - p_lr
        if basis is None:
            rotation = np.eye(RANK)
        else:
            p, _, qt = np.linalg.svd(right.T @ basis)
            rotation = p @ qt
        basis = right @ rotation
        spectral = (left @ rotation) * values

        # Features of all four states (one row each).
        squared = (residual ** 2).reshape(4, 16)
        phi = np.concatenate(
            (
                one_hot,
                p_lr.reshape(4, 16),
                spectral.reshape(4, 8),
                np.full((4, 1), 0.25 * math.sqrt(float(squared.sum()))),
                0.5 * np.sqrt(squared.sum(axis=1, keepdims=True)),
            ),
            axis=1,
        )
        features = phi[state]

        # Learn from yesterday's action.
        if prev_action is not None:
            weight = ACTIONS[prev_action]
            reward = weight * (close[i] / close[i - 1] - 1.0) - REWARD_COST * abs(weight - weight_before)
            delta = reward + GAMMA * np.max(q @ features) - q[prev_action] @ prev_phi
            q[prev_action] += STEP * delta * prev_phi / (prev_phi @ prev_phi)
            weight_before = weight

        # Epsilon-greedy choice with the updated weights.
        uniform, random_action = draws(int(ordinals[i]))
        action = random_action if uniform < EXPLORE else int(np.argmax(q @ features))

        prev_state, prev_action, prev_phi = state, action, features

    return action


class Strategy(BaseStrategy):
    universe = ["BTC-USD"]
    rebalance = "I"
    decision_times = ["close-1"]
    bar = "1Min"
    fields = ["high", "low", "close"]
    lookback = WINDOW_DAYS * MINUTES_PER_DAY

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        decision_day = ctx.date.toordinal()
        if decision_day < LEARNER_START:
            return {TICKER: 0.0}

        ordinals, high, low, close = daily_bars(prices)
        if ordinals.size == 0 or ordinals[-1] != decision_day:
            return None  # no minute data for the decision day

        states = market_states(high, low, close)
        return {TICKER: float(ACTIONS[replay(ordinals, states, close)])}
