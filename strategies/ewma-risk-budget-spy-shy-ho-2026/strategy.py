"""Margin-calibrated EWMA risk-budget allocation between SPY and SHY.

Paper: Ho, H., Cha, J., Min, H. S., Pham, L. K. and Luong, H. T. H. (2026),
"When Does Uncertainty Calibration Exhaust the Risk Budget? Mathematical
Feasibility Analysis and a Convergence-Audited Neural-EWMA Comparison",
International Journal of Financial Studies 14, 327. doi:10.3390/ijfs14110327

Rules (meta.json "rules"):
1. Trade only SPY and SHY, always fully invested: SPY weight w and SHY weight
   1 - w, with w chosen from the 201 values 0, 0.005, ..., 1. No cash, short
   positions or leverage.
2. Decision epochs are every fifth NYSE session, giving consecutive,
   non-overlapping five-session episodes. The grid is anchored on 12 December
   2017, the paper's first evaluation date: a session is an epoch if its number
   of NYSE sessions from that date, before or after, is a multiple of 5.
   Holiday weeks do not shorten an episode.
3. Risk forecast at any session s: let r_i be the vector of daily simple
   close-to-close returns (SPY, SHY). Run S_i = 0.94 * S_(i-1) + 0.06 * r_i r_i'
   up to s, without subtracting the mean, and set Qhat_s = 5 * S_s. The forecast
   risk of weight w is rho_hat_s(w) = sqrt(v' Qhat_s v), with v = (w, 1 - w).
4. Calibration scores: the past epochs s are the earlier sessions on the same
   grid whose outcome is complete, meaning s + 6 sessions is not after the
   current epoch d. For each, Qreal_s is the sum of r_i r_i' over the returns
   i = s+2, ..., s+6. The score is S_s = max(0, max over the 201 weights of
   [sqrt(v' Qreal_s v) - rho_hat_s(w)]), where Qhat_s uses only returns up to s.
5. Margin q: the 90th percentile (linear interpolation) of the most recent
   matured scores, at most 126 of them and at least 35. If fewer than 35 exist,
   make no trade.
6. Risk budget: B = 0.12 * sqrt(5/252). A weight w is feasible when
   rho_hat_d(w) + q <= B at the epoch d.
7. At each epoch, among feasible grid weights choose the target that minimises
   0.5 * (w - 0.8)^2 + 0.01 * |w - w_prev|. w_prev is the drifted SPY weight of
   the portfolio before trading (0.8 if there is no position yet).
8. If no grid weight is feasible, the target is the grid weight with the lowest
   forecast risk rho_hat_d(w).
9. Keep the target unchanged for the five sessions of the episode and rebalance
   back to it every day: on each session, return the target set at the latest
   epoch.

Implementation notes
* Session numbers come from a rule-based NYSE holiday calendar (plus the special
  closures of 2018-12-05 and 2025-01-09), so the grid does not move with the
  sliding price window.
* The calculation uses a fixed-length window ending at the latest epoch
  (LOOKBACK - 4 rows). The target is therefore identical on all five sessions of
  an episode.
* The EWMA starts at r r' of the first return in that window and runs forward
  once. A past epoch needs at least 20 returns of warm-up to give a score.
* No state is kept, so the chain of targets is rebuilt at each call over the
  epochs in the window that have at least 35 matured scores. The first of them
  uses w_prev = 0.8. Later ones use the previous target drifted by the single
  day's returns into the epoch (the portfolio is rebalanced daily).
  ctx.holdings is not used.
* Ties in the objective go to the weight closer to w_prev. Ties in the fallback
  go to the lower SPY weight.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

LOOKBACK = 700
EPISODE = 5
ANCHOR = np.datetime64("2017-12-12")
FIRST_CALENDAR_YEAR = 2014
SPECIAL_CLOSURES = ("2018-12-05", "2025-01-09")
DECAY = 0.94
MIN_WARMUP = 20
MIN_SCORES = 35
MAX_SCORES = 126
PERCENTILE = 90.0
BUDGET = 0.12 * math.sqrt(5.0 / 252.0)
HOME_WEIGHT = 0.8
TURNOVER_PENALTY = 0.01
TOL = 1e-12

GRID = np.arange(201) / 200.0
MIXES = np.column_stack([GRID, 1.0 - GRID])


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> pd.Timestamp:
    first = pd.Timestamp(year=year, month=month, day=1)
    offset = (weekday - first.day_of_week) % 7
    return first + pd.Timedelta(days=offset + 7 * (n - 1))


def _observed(day: pd.Timestamp) -> pd.Timestamp:
    if day.day_of_week == 5:
        return day - pd.Timedelta(days=1)
    if day.day_of_week == 6:
        return day + pd.Timedelta(days=1)
    return day


def _good_friday(year: int) -> pd.Timestamp:
    a = year % 19
    b, c = divmod(year, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    j = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * j) // 451
    month, day = divmod(h + j - 7 * m + 114, 31)
    easter = pd.Timestamp(year=year, month=month, day=day + 1)
    return easter - pd.Timedelta(days=2)


def _nyse_holidays(last_year: int) -> np.ndarray:
    days: list[pd.Timestamp] = []
    for year in range(FIRST_CALENDAR_YEAR, last_year + 1):
        new_year = pd.Timestamp(year=year, month=1, day=1)
        if new_year.day_of_week != 5:
            days.append(_observed(new_year))
        may_end = pd.Timestamp(year=year, month=5, day=31)
        days.append(_nth_weekday(year, 1, 0, 3))
        days.append(_nth_weekday(year, 2, 0, 3))
        days.append(_good_friday(year))
        days.append(may_end - pd.Timedelta(days=may_end.day_of_week))
        if year >= 2022:
            days.append(_observed(pd.Timestamp(year=year, month=6, day=19)))
        days.append(_observed(pd.Timestamp(year=year, month=7, day=4)))
        days.append(_nth_weekday(year, 9, 0, 1))
        days.append(_nth_weekday(year, 11, 3, 4))
        days.append(_observed(pd.Timestamp(year=year, month=12, day=25)))
    days.extend(pd.Timestamp(d) for d in SPECIAL_CLOSURES)
    return pd.DatetimeIndex(days).values.astype("datetime64[D]")


def _risk(cov: np.ndarray) -> np.ndarray:
    variance = np.einsum("ij,jk,ik->i", MIXES, cov, MIXES)
    return np.sqrt(np.maximum(variance, 0.0))


def _select(risk: np.ndarray, margin: float, w_prev: float) -> float:
    feasible = np.flatnonzero(risk + margin <= BUDGET + TOL)
    if feasible.size == 0:
        lowest = np.flatnonzero(risk <= risk.min() + TOL)
        return float(GRID[lowest[0]])
    w = GRID[feasible]
    objective = 0.5 * (w - HOME_WEIGHT) ** 2 + TURNOVER_PENALTY * np.abs(w - w_prev)
    best = w[objective <= objective.min() + TOL]
    return float(best[np.argmin(np.abs(best - w_prev))])


def _latest_target(closes: np.ndarray, epochs: list[int]) -> float | None:
    """Rebuild the chain of epoch targets and return the last one."""
    n = len(closes)
    returns = np.zeros_like(closes)
    returns[1:] = closes[1:] / closes[:-1] - 1.0

    forecast = np.zeros((n, 2, 2))
    ewma = np.outer(returns[1], returns[1])
    forecast[1] = EPISODE * ewma
    for i in range(2, n):
        ewma = DECAY * ewma + (1.0 - DECAY) * np.outer(returns[i], returns[i])
        forecast[i] = EPISODE * ewma

    scored: list[tuple[int, float]] = []
    for s in epochs:
        if s < MIN_WARMUP or s + 6 > n - 1:
            continue
        outcome = returns[s + 2 : s + 7]
        shortfall = _risk(outcome.T @ outcome) - _risk(forecast[s])
        scored.append((s, max(0.0, float(shortfall.max()))))

    target: float | None = None
    for d in epochs:
        matured = [score for s, score in scored if s + 6 <= d]
        if len(matured) < MIN_SCORES:
            continue
        margin = float(np.percentile(matured[-MAX_SCORES:], PERCENTILE))
        if target is None:
            w_prev = HOME_WEIGHT
        else:
            r_spy, r_shy = float(returns[d, 0]), float(returns[d, 1])
            growth = 1.0 + target * r_spy + (1.0 - target) * r_shy
            w_prev = target * (1.0 + r_spy) / growth
        target = _select(_risk(forecast[d]), margin, w_prev)
    return target


class Strategy(BaseStrategy):
    universe = ["SPY", "SHY"]
    rebalance = "D"
    lookback = LOOKBACK

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        data = prices[["SPY", "SHY"]].dropna()
        if data.empty:
            return None
        dates = data.index.values.astype("datetime64[D]")
        numbers = np.busday_count(ANCHOR, dates, holidays=_nyse_holidays(ctx.date.year))
        on_grid = np.flatnonzero(numbers % EPISODE == 0)
        if on_grid.size == 0:
            return None

        last = int(on_grid[-1])
        first = max(0, last - (LOOKBACK - EPISODE))
        closes = data.iloc[first : last + 1].to_numpy(dtype=float)
        if len(closes) < 2:
            return None
        epochs = [int(p) - first for p in on_grid if p >= first]

        target = _latest_target(closes, epochs)
        if target is None:
            return None
        return {"SPY": target, "SHY": 1.0 - target}
