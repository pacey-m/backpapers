"""Margin-calibrated EWMA risk budget on gold and 2-year Treasury futures.

Paper: Ho, H., Cha, J., Min, H. S., Pham, L. K. and Luong, H. T. H. (2026),
"When Does Uncertainty Calibration Exhaust the Risk Budget? Mathematical
Feasibility Analysis and a Convergence-Audited Neural-EWMA Comparison",
International Journal of Financial Studies 14, 327. doi:10.3390/ijfs14110327

Rules (meta.json "rules"):
1. Two legs: GC=F is the risky leg (the paper's SPY) and ZT=F the defensive leg
   (the paper's SHY). Use daily simple close-to-close returns of both. Within the
   two-leg sleeve the gold share is w and the Treasury share is 1-w, with w on the
   grid 0, 0.005, ..., 1 (201 values).
2. Decisions are made once every five NYSE sessions, in non-overlapping episodes,
   on a fixed calendar counted from 2017-12-12 (the paper's first decision date).
   A decision uses data up to that close and trades at the next close.
3. Risk forecast at a decision: the EWMA of the outer products of the daily return
   vectors, without demeaning, with decay 0.94 (S = 0.94*S + 0.06*r*r'), updated
   through the decision date and multiplied by 5 to give the five-session matrix
   Qhat. The forecast risk of a weight w is rho(w;Qhat) = sqrt(v'Qhat v) with
   v = (w, 1-w).
4. Calibration scores: for each earlier decision epoch e on the same five-session
   calendar, the realised matrix Qreal_e is the plain sum of the five outer
   products of the daily returns at sessions e+2 to e+6. The epoch counts only
   once session e+6 has closed. Its score is
   S_e = max(0, max over the 201 weights of [rho(w;Qreal_e) - rho(w;Qhat_e)]).
5. Margin q: the empirical 90th percentile (linear interpolation) of the most
   recent matured scores, at most 126 of them. At least 35 are required; with
   fewer, hold no position.
6. Admissible portfolios: sleeve exposure s from 0.5 to 1 in steps of 0.005, so
   cash is at most 50%. A pair (s, w) is admissible if s*(rho(w;Qhat) + q) <= B,
   where B = 0.12*sqrt(5/252). Futures weights are GC=F = s*w and
   ZT=F = s*(1-w); cash is 1-s.
7. Among admissible pairs, choose the u = (gold, Treasury, cash) that minimises
   0.25 * sum of squared differences from (0.8, 0.2, 0) plus 0.005 * sum of
   absolute differences from the current drifted portfolio.
8. If no pair is admissible, take the pair with the lowest estimated upper risk:
   s = 0.5 and w at the grid point with the smallest forecast risk.
9. Hold the chosen target for the five-session episode, rebalancing daily back to
   the same weights (return the same target every session). Choose no new target
   until the next decision.

Implementation notes
* The five-session calendar is counted in NYSE sessions from 2017-12-12, using a
  holiday list built by rule. A decision date has a session count divisible by 5.
* No state is kept between calls. Every session recomputes the target of the
  latest decision date d from returns ending at d (a fixed number of rows), so all
  sessions of an episode return the same target.
* The previous target, needed for the turnover term, is recomputed by running the
  decision chain over the last 18 episodes (never before 2017-12-12), starting
  from (0.8, 0.2, 0). The window is long enough for each of these decisions to
  have 126 calibration scores.
* The drifted portfolio is the previous target moved by the decision date's daily
  returns (cash returns zero).
* The EWMA starts from the outer product of the first return in the history. An
  epoch's forecast counts only once it has at least 20 returns behind it.
* Ties in the grid search go to the first minimum (lowest s, then lowest w).
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

GOLD = "GC=F"
TREASURY = "ZT=F"

FIRST_DECISION = pd.Timestamp("2017-12-12")
SPECIAL_CLOSURES = ("2018-12-05", "2025-01-09")
EPISODE = 5
DECAY = 0.94
MIN_WARMUP_RETURNS = 20
PERCENTILE = 90
MAX_SCORES = 126
MIN_SCORES = 35
BUDGET = 0.12 * math.sqrt(EPISODE / 252.0)
TOLERANCE = 1e-12
PREFERRED = (0.8, 0.2, 0.0)
ALL_CASH = (0.0, 0.0, 1.0)
QUADRATIC_PENALTY = 0.25
TURNOVER_PENALTY = 0.005
CHAIN_EPISODES = 18
HISTORY = 745  # daily returns ending at the decision date

W_GRID = np.arange(201) / 200.0          # gold share of the sleeve: 0, 0.005, ..., 1
S_GRID = np.arange(100, 201) / 200.0     # sleeve exposure: 0.5, 0.505, ..., 1


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> pd.Timestamp:
    first = pd.Timestamp(year, month, 1)
    day = 1 + (weekday - first.day_of_week) % 7 + 7 * (n - 1)
    return pd.Timestamp(year, month, day)


def _good_friday(year: int) -> pd.Timestamp:
    a = year % 19
    b, c = divmod(year, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    offset = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * offset) // 451
    month, day = divmod(h + offset - 7 * m + 114, 31)
    return pd.Timestamp(year, month, day + 1) - pd.Timedelta(days=2)


def _observed(holiday: pd.Timestamp) -> pd.Timestamp:
    """Saturday holidays move to Friday, Sunday holidays to Monday."""
    if holiday.day_of_week == 5:
        return holiday - pd.Timedelta(days=1)
    if holiday.day_of_week == 6:
        return holiday + pd.Timedelta(days=1)
    return holiday


def _nyse_holidays(year: int) -> list[pd.Timestamp]:
    new_year = pd.Timestamp(year, 1, 1)
    if new_year.day_of_week == 6:  # a Saturday New Year is not moved to Friday
        new_year = new_year + pd.Timedelta(days=1)
    may_end = pd.Timestamp(year, 5, 31)
    days = [
        new_year,
        _nth_weekday(year, 1, 0, 3),                          # Martin Luther King Jr.
        _nth_weekday(year, 2, 0, 3),                          # Presidents Day
        _good_friday(year),
        may_end - pd.Timedelta(days=may_end.day_of_week),     # Memorial Day
        _observed(pd.Timestamp(year, 7, 4)),
        _nth_weekday(year, 9, 0, 1),                          # Labor Day
        _nth_weekday(year, 11, 3, 4),                         # Thanksgiving
        _observed(pd.Timestamp(year, 12, 25)),
    ]
    if year >= 2022:
        days.append(_observed(pd.Timestamp(year, 6, 19)))     # Juneteenth
    return days


def _session_count(date: pd.Timestamp) -> int:
    """NYSE sessions from the first decision date to ``date`` (0 on that date)."""
    days = [pd.Timestamp(day) for day in SPECIAL_CLOSURES]
    for year in range(FIRST_DECISION.year, date.year + 1):
        days.extend(_nyse_holidays(year))
    holidays = np.array([day.to_datetime64() for day in days], dtype="datetime64[D]")
    return int(np.busday_count(
        FIRST_DECISION.to_datetime64().astype("datetime64[D]"),
        date.to_datetime64().astype("datetime64[D]"),
        holidays=holidays,
    ))


def _rho(matrices: np.ndarray) -> np.ndarray:
    """Risk on the weight grid for rows of (gold var, covariance, Treasury var)."""
    variance = (
        matrices[:, 0:1] * W_GRID ** 2
        + 2.0 * matrices[:, 1:2] * W_GRID * (1.0 - W_GRID)
        + matrices[:, 2:3] * (1.0 - W_GRID) ** 2
    )
    return np.sqrt(np.maximum(variance, 0.0))


def _choose(risk: np.ndarray, margin: float,
            current: tuple[float, float, float]) -> tuple[float, float, float]:
    """The target (gold, Treasury, cash) given forecast risk on the weight grid."""
    exposure = S_GRID[:, None]
    gold = exposure * W_GRID
    treasury = exposure * (1.0 - W_GRID)
    cash = 1.0 - exposure

    admissible = exposure * (risk + margin) <= BUDGET + TOLERANCE
    if not admissible.any():
        share = float(W_GRID[int(np.argmin(risk))])
        low = float(S_GRID[0])
        return (low * share, low * (1.0 - share), 1.0 - low)

    distance = (
        (gold - PREFERRED[0]) ** 2
        + (treasury - PREFERRED[1]) ** 2
        + (cash - PREFERRED[2]) ** 2
    )
    turnover = (
        np.abs(gold - current[0])
        + np.abs(treasury - current[1])
        + np.abs(cash - current[2])
    )
    objective = QUADRATIC_PENALTY * distance + TURNOVER_PENALTY * turnover
    objective = np.where(admissible, objective, np.inf)
    row, col = np.unravel_index(int(np.argmin(objective)), objective.shape)
    return (float(gold[row, col]), float(treasury[row, col]), float(1.0 - S_GRID[row]))


def _drift(target: tuple[float, float, float],
           returns: np.ndarray) -> tuple[float, float, float]:
    """``target`` after one day of (gold, Treasury) returns; cash returns zero."""
    gold = target[0] * (1.0 + float(returns[0]))
    treasury = target[1] * (1.0 + float(returns[1]))
    growth = 1.0 + target[0] * float(returns[0]) + target[1] * float(returns[1])
    return (gold / growth, treasury / growth, target[2] / growth)


class Strategy(BaseStrategy):
    universe = ["GC=F", "ZT=F"]
    rebalance = "D"
    lookback = 750

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        returns = prices[[GOLD, TREASURY]].pct_change().iloc[1:].to_numpy()

        # Latest decision date d on the fixed five-session calendar.
        count = _session_count(ctx.date)
        since_decision = count % EPISODE
        end = len(returns) - since_decision
        history = returns[max(end - HISTORY, 0):end]
        n = len(history)

        gold, treasury = history[:, 0], history[:, 1]
        products = pd.DataFrame(
            np.column_stack([gold * gold, gold * treasury, treasury * treasury])
        )
        forecast = EPISODE * products.ewm(alpha=1.0 - DECAY, adjust=False).mean().to_numpy()
        realised = products.rolling(EPISODE).sum().to_numpy()

        # Earlier decisions to replay (none before the first decision date).
        episodes = min(CHAIN_EPISODES, max((count - since_decision) // EPISODE, 0))

        # Scores of epochs e = d - 5k; k >= 2 means session e+6 has closed.
        lags = np.arange(2, MAX_SCORES + 2 + episodes)
        epochs = n - 1 - EPISODE * lags
        usable = epochs >= MIN_WARMUP_RETURNS - 1
        lags, epochs = lags[usable], epochs[usable]
        gaps = _rho(realised[epochs + 6]) - _rho(forecast[epochs])
        scores = np.maximum(gaps.max(axis=1), 0.0)

        target = ALL_CASH
        for back in range(episodes, -1, -1):
            decision = n - 1 - EPISODE * back
            if back == episodes:
                current = PREFERRED
            else:
                current = _drift(target, history[decision])

            matured = scores[(lags >= back + 2) & (lags <= back + 1 + MAX_SCORES)]
            if len(matured) < MIN_SCORES:
                target = ALL_CASH
                continue
            margin = float(np.percentile(matured, PERCENTILE))
            risk = _rho(forecast[decision:decision + 1])[0]
            target = _choose(risk, margin, current)

        return {GOLD: float(target[0]), TREASURY: float(target[1])}
