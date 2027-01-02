"""Low-rank online reinforcement learner on Bitcoin.

Paper: Aldridge, I. (2026), "Building AI Agents for Nonstationary Environments in
Finance and Beyond", arXiv:2612.30728. https://arxiv.org/abs/2612.30728

Rules (meta.json "rules"):
1. Trade BTC-USD only, on the crypto calendar (every UTC day is a session). From
   1 January 2022, decide once each day t at 23:59 UTC (one minute before the
   close), so that the order fills at the 24:00 UTC close and the position is held
   to the next day's close. Day t's close C_t, High_t and Low_t are the last,
   highest and lowest prices of that UTC day up to the decision.
2. Trend bit: 1 if C_t is above its 20-day exponential moving average of daily
   closes, including C_t (smoothing 2/21, recursive form), else 0.
3. Volatility bit: sigma_t = sqrt(ln(High_t/Low_t)^2 / (4 ln 2)). The bit is 1 if
   sigma_t is strictly above the median of sigma over days t-60 to t-1, else 0.
4. State s_t = 2*trend + volatility. Actions: 0 Flat (0), 1 Half-Long (+0.5),
   2 Full-Long (+1.0), 3 Short (-0.5). The target weight is that of the chosen
   action; the rest stays in cash.
5. r_t = w(a_{t-1}) * (C_t/C_{t-1} - 1) - 0.0002 * |w(a_{t-1}) - w(a_{t-2})|, the
   weight before the first action being 0. Discount factor 0.95.
6. Add (s_{t-1}, a_{t-1}, s_t) and keep the latest 120 transitions made since the
   2022 start. Count next states for each of the 16 rows (4*state + action), add
   0.1 to every cell and normalise each row. This gives P_hat.
7. SVD P_hat = U S V', keep the 2 largest singular values. Project each row of the
   rank-2 matrix onto the probability simplex to get P_lr. P_res = P_hat - P_lr.
8. Procrustes: A = current first 2 right singular vectors, B = previous day's
   aligned basis, A'B = P D Q', R = P Q'. U_aligned = U_2 R, V_aligned = A R (the
   next B). R is the identity on the first decision day.
9. phi_t(s), 30 numbers: one-hot of s (4); P_lr rows of the four (s, action) pairs
   (16); the same rows of U_aligned times diag(two singular values) (8);
   ||P_res||_F / 4; ||P_res rows of state s||_F / 2.
10. Q(s,a) = w_a . phi(s), weights zero on 1 January 2022. Before today's decision,
    delta = r_t + 0.95 * max_a Q_t(s_t, a) - w_{a_{t-1}} . phi_{t-1}(s_{t-1}), then
    w_{a_{t-1}} += 0.18 * delta * phi_{t-1} / (1e-8 + ||phi_{t-1}||^2). Q_t uses
    today's features and the weights before the update.
11. With probability 0.10 pick an action uniformly at random, otherwise the one
    with the largest w_a . phi_t(s_t), ties to the lowest index. Draws come from a
    fixed seed tied to the calendar date.
12. Purely online, no training period: weights, transitions and basis are empty on
    1 January 2022. Earlier prices only warm up the moving average and the median.

Implementation notes
* 1-minute bars are indexed by their end time. UTC day D is the bars ending after
  D 00:00 and no later than D 23:59. Past days are built the same way as today, so
  the last minute of every day is left out.
* No state is kept between calls: each call replays the learner from 1 January 2022.
* lookback is every minute from 2015-01-01 to the 23:59 decision on 2022-01-01
  (1,440 bars a day), so the backtest starts there. Decisions dated before 2022
  hold nothing. The EMA uses every day in the window.
* The fixed window reaches back to the warm-up for 2022 only until about late 2028.
  After that a full replay is impossible, and the code raises an error rather than
  silently starting the learner later.
* Days with no bars, or a missing or non-positive high, low or close, are skipped.
  If today is such a day, the position is kept.
* Random draws use a SplitMix64 hash of (seed, date), so reruns are identical.
* The target weight is sent every day (the paper's constant daily weight), so
  price drift is traded back to the target.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "BTC-USD"
START_ORDINAL = pd.Timestamp("2022-01-01").toordinal()
HISTORY_DAYS = 2557          # 2015-01-01 to 2021-12-31
MINUTES_PER_DAY = 1440

EMA_SPAN = 20
VOL_WINDOW = 60
ACTION_WEIGHTS = (0.0, 0.5, 1.0, -0.5)
N_STATES = 4
N_ACTIONS = 4
N_FEATURES = 30
REWARD_COST = 0.0002
GAMMA = 0.95
MEMORY = 120
SMOOTHING = 0.1
RANK = 2
STEP = 0.18
NORM_FLOOR = 1e-8
EPSILON = 0.10

SEED = 2026
MASK64 = (1 << 64) - 1
GOLDEN = 0x9E3779B97F4A7C15


def _mix(value: int) -> int:
    """SplitMix64 output function."""
    z = value & MASK64
    z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & MASK64
    z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & MASK64
    return z ^ (z >> 31)


def _draws(ordinal: int) -> tuple[float, int]:
    """A uniform number in [0, 1) and an action index, fixed by the calendar date."""
    base = (SEED << 32) + ordinal
    uniform = (_mix(base + GOLDEN) >> 11) / float(1 << 53)
    action = _mix(base + 2 * GOLDEN) >> 62  # top two bits: 0 to 3
    return uniform, action


def _daily_bars(prices: pd.DataFrame) -> tuple[list[int], np.ndarray, np.ndarray, np.ndarray]:
    """Date ordinal, high, low and close of each UTC day, up to 23:59."""
    index = prices.index
    high = prices["high"][TICKER].to_numpy()
    low = prices["low"][TICKER].to_numpy()
    close = prices["close"][TICKER].to_numpy()

    minute = pd.Timedelta(minutes=1)
    days = pd.date_range((index[0] - minute).normalize(), (index[-1] - minute).normalize(), freq="D")
    starts = index.searchsorted(days, side="right")
    ends = index.searchsorted(days + pd.Timedelta(hours=23, minutes=59), side="right")

    ordinals: list[int] = []
    highs: list[float] = []
    lows: list[float] = []
    closes: list[float] = []
    for day, first, end in zip(days, starts, ends):
        if end <= first:
            continue
        day_high = float(np.fmax.reduce(high[first:end]))
        day_low = float(np.fmin.reduce(low[first:end]))
        day_close = float(close[end - 1])
        if not (day_high > 0.0 and day_low > 0.0 and day_close > 0.0):
            continue
        ordinals.append(day.toordinal())
        highs.append(day_high)
        lows.append(day_low)
        closes.append(day_close)
    return ordinals, np.array(highs), np.array(lows), np.array(closes)


def _states(high: np.ndarray, low: np.ndarray, close: np.ndarray) -> np.ndarray:
    """s = 2 * trend bit + volatility bit for every day."""
    ema = pd.Series(close).ewm(span=EMA_SPAN, adjust=False).mean().to_numpy()
    sigma = np.sqrt(np.log(high / low) ** 2 / (4.0 * math.log(2.0)))
    median = pd.Series(sigma).rolling(VOL_WINDOW).median().shift(1).to_numpy()
    return 2 * (close > ema).astype(int) + (sigma > median).astype(int)


def _project_rows(matrix: np.ndarray) -> np.ndarray:
    """Euclidean projection of each row onto the probability simplex."""
    ordered = -np.sort(-matrix, axis=1)
    excess = np.cumsum(ordered, axis=1) - 1.0
    positions = np.arange(1, matrix.shape[1] + 1)
    support = np.sum(ordered - excess / positions > 0.0, axis=1)
    theta = excess[np.arange(matrix.shape[0]), support - 1] / support
    return np.maximum(matrix - theta[:, None], 0.0)


def _features(counts: np.ndarray, state: int, basis: np.ndarray | None) -> tuple[np.ndarray, np.ndarray]:
    """phi_t(state) and today's aligned right basis."""
    smoothed = counts + SMOOTHING
    p_hat = smoothed / smoothed.sum(axis=1, keepdims=True)
    u, sigma, vt = np.linalg.svd(p_hat, full_matrices=False)
    u_top, sigma_top, v_top = u[:, :RANK], sigma[:RANK], vt[:RANK].T

    p_lr = _project_rows((u_top * sigma_top) @ v_top.T)
    p_res = p_hat - p_lr

    if basis is None:
        rotation = np.eye(RANK)
    else:
        left, _, right_t = np.linalg.svd(v_top.T @ basis)
        rotation = left @ right_t
    u_aligned = u_top @ rotation
    v_aligned = v_top @ rotation

    rows = slice(N_ACTIONS * state, N_ACTIONS * state + N_ACTIONS)
    one_hot = np.zeros(N_STATES)
    one_hot[state] = 1.0
    residuals = np.array([np.linalg.norm(p_res) / 4.0, np.linalg.norm(p_res[rows]) / 2.0])
    phi = np.concatenate([one_hot, p_lr[rows].ravel(), (u_aligned[rows] * sigma_top).ravel(), residuals])
    return phi, v_aligned


def _replay(ordinals: list[int], states: np.ndarray, closes: np.ndarray) -> int:
    """Run the learner over the days given (the first is the 2022 start); return the last action."""
    q_weights = np.zeros((N_ACTIONS, N_FEATURES))
    counts = np.zeros((N_STATES * N_ACTIONS, N_STATES))
    transitions: list[tuple[int, int]] = []
    basis: np.ndarray | None = None
    prev_state = 0
    prev_action: int | None = None
    prev_close = 0.0
    prev_phi = np.zeros(N_FEATURES)
    weight_before = 0.0  # w(a_{t-2})

    for ordinal, state, close in zip(ordinals, states.tolist(), closes.tolist()):
        reward = 0.0
        if prev_action is not None:
            prev_weight = ACTION_WEIGHTS[prev_action]
            reward = prev_weight * (close / prev_close - 1.0) - REWARD_COST * abs(prev_weight - weight_before)
            weight_before = prev_weight
            row = N_ACTIONS * prev_state + prev_action
            transitions.append((row, state))
            counts[row, state] += 1.0
            if len(transitions) > MEMORY:
                old_row, old_state = transitions[-MEMORY - 1]
                counts[old_row, old_state] -= 1.0

        phi, basis = _features(counts, state, basis)

        if prev_action is not None:
            target = reward + GAMMA * float(np.max(q_weights @ phi))  # weights before the update
            delta = target - float(q_weights[prev_action] @ prev_phi)
            q_weights[prev_action] += STEP * delta * prev_phi / (NORM_FLOOR + float(prev_phi @ prev_phi))

        uniform, random_action = _draws(ordinal)
        if uniform < EPSILON:
            action = random_action
        else:
            action = int(np.argmax(q_weights @ phi))  # ties go to the lowest index

        prev_state, prev_action, prev_close, prev_phi = state, action, close, phi

    return prev_action


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "I"
    decision_times = ["close-1"]
    bar = "1Min"
    fields = ["high", "low", "close"]
    lookback = HISTORY_DAYS * MINUTES_PER_DAY + MINUTES_PER_DAY - 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        today = ctx.date.toordinal()
        if today < START_ORDINAL:
            return {}

        ordinals, high, low, close = _daily_bars(prices)
        if not ordinals or ordinals[-1] != today:
            return None

        start = int(np.searchsorted(ordinals, START_ORDINAL))
        if start < VOL_WINDOW:
            raise ValueError("the price window no longer reaches the warm-up before 2022-01-01")

        states = _states(high, low, close)
        action = _replay(ordinals[start:], states[start:], close[start:])
        return {TICKER: float(ACTION_WEIGHTS[action])}
