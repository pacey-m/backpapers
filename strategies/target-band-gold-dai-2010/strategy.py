"""Two-year wealth target with a no-trade band on gold futures.

Paper: Dai, M., Xu, Z. Q. and Zhou, X. Y. (2010), "Continuous-Time Markowitz's
Model with Transaction Costs", SIAM Journal on Financial Mathematics.
doi:10.1137/080742889 (arXiv:0906.0678)

Rules (meta.json "rules"):
1. Fixed model parameters, never estimated from data: annual excess return of
   gold a = 0.10, annual volatility s = 0.20, model buy cost lam = 0.02, model
   sell cost mu = 0.02, horizon T = 2 years, interest rate 0, target terminal
   wealth z = 1.10 per 1.00 of wealth at the start of a cycle. These shape the
   band only; they are not the backtest's trading costs.
2. Cycles last two calendar years. A cycle starts at the close of the last NYSE
   session of every odd year (2017, 2019, 2021, ...) and runs until the next
   such close, where a new cycle starts with wealth reset to 1. Elapsed time is
   tau = n / 252, where n is the number of sessions since the cycle start,
   capped at 2.
3. Band boundaries: solve backwards from tau = 2 for v(tau, x) on x < 0, with
   terminal value v = x + 1 - mu. v is kept between the lower obstacle
   x + 1 - mu and the upper obstacle x + 1 + lam. Where it is strictly between
   them it satisfies v_tau + 0.5 s^2 x^2 v_xx - a x v_x + (a + s^2) v
   + s^2 (2 x^2 v_x / v - x^2 v_x^2 / v - 2x) = 0.
4. Numerical scheme: use 600 points equally spaced in y = ln(-x), from x = -1.1
   to x = -40, and time steps of 1/252 year. Treat the linear terms implicitly
   and the terms divided by v explicitly (from the previously computed time
   level). After each step clip v to the two obstacles. At x = -1.1 set v to the
   lower obstacle; at x = -40 impose v_x = 1.
5. At each time, the sell boundary xs(tau) is the most negative x of the
   contiguous region, starting at x = -1.1, where v equals the lower obstacle.
   The buy boundary xb(tau) is the least negative x of the region, reaching
   x = -40, where v equals the upper obstacle.
6. Set xb = minus infinity when tau >= 2 - ln((1 + lam) / (1 - mu)) / a (about
   the last 0.4 years), or when no grid point lies on the upper obstacle.
7. Compute B as the integral over tau from 0 to 2 of
   [a (1 + lam) xb + (a + s^2 / 2) (1 + lam)^2] / (xb + 1 + lam)^2, taking the
   integrand as 0 where xb is minus infinity. Set K = exp(2 B) and the cycle's
   wealth ceiling ell = (z - K) / (1 - K).
8. Position band at time tau: with gap G = ell - W (W = current model wealth),
   the gold exposure in wealth units must lie between G / (-xb(tau) - 1) and
   G / (-xs(tau) - 1). The lower limit is 0 when xb is minus infinity. If G <= 0
   or W <= 0, the exposure is 0.
9. Model path from the cycle start: at the start, W = 1 and exposure Y equals
   the lower limit at tau = 0. On each later session with gold futures return r,
   first set W = W + Y r and Y = Y (1 + r), then move Y to the nearest edge of
   the band only if it lies outside it. After every step cap Y at 2 W, and never
   let it be negative.
10. Orders: the target weight in GC=F is Y / W. Send it at a cycle start, on
    sessions where the model path had to move Y (band edge or cap), on the
    strategy's first decision, and when no position is held although Y > 0.
    Otherwise make no change and let the position drift. All other capital stays
    in cash.
11. The rule never shorts gold. It is expected to be long almost all the time,
    with exposure that varies through each cycle; it is flat only if the wealth
    ceiling is reached or wealth is exhausted.

Implementation notes
* The boundaries depend only on the fixed parameters, so they are computed once
  when the module is loaded. The PDE is solved in y = ln(-x), with central
  differences and a constant implicit matrix that is inverted once.
* B is integrated with the trapezoidal rule on the daily time grid.
* At tau = 2 exactly, v is the terminal value, which lies on the lower obstacle
  at every grid point, so xs = -40 (read literally). Only a cycle with more than
  504 sessions reaches this on its last day.
* The last NYSE session of a year is taken as the last weekday on or before
  31 December. On that day of an odd year the new cycle starts (n = 0).
* The model path is rebuilt from the cycle start on every call, using daily
  returns of the back-adjusted series; no state is kept.
* The strategy's first decision holds no position, so it is covered by the
  "no position held although Y > 0" condition (with Y = 0 there is nothing to
  send).
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "GC=F"

DRIFT = 0.10
VOL = 0.20
BUY_COST = 0.02
SELL_COST = 0.02
HORIZON_YEARS = 2
TARGET_WEALTH = 1.10

SESSIONS_PER_YEAR = 252
STEPS = HORIZON_YEARS * SESSIONS_PER_YEAR
GRID_POINTS = 600
X_NEAR = -1.1
X_FAR = -40.0
TOLERANCE = 1e-10
MAX_EXPOSURE = 2.0


def _solve_boundaries() -> tuple[np.ndarray, np.ndarray]:
    """Sell and buy boundaries (xs, xb) at tau = k / 252 for k = 0..STEPS."""
    y = np.linspace(math.log(-X_NEAR), math.log(-X_FAR), GRID_POINTS)
    h = float(y[1] - y[0])
    ey = np.exp(y)
    x = -ey
    lower = x + 1.0 - SELL_COST
    upper = x + 1.0 + BUY_COST
    dt = 1.0 / SESSIONS_PER_YEAR
    variance = VOL ** 2

    diffusion = 0.5 * variance / h ** 2
    advection = (DRIFT + 0.5 * variance) / (2.0 * h)
    matrix = np.zeros((GRID_POINTS, GRID_POINTS))
    rows = np.arange(1, GRID_POINTS - 1)
    matrix[rows, rows - 1] = -(diffusion + advection)
    matrix[rows, rows] = 1.0 / dt + 2.0 * diffusion - (DRIFT + variance)
    matrix[rows, rows + 1] = -(diffusion - advection)
    matrix[0, 0] = 1.0
    matrix[-1, -1] = 1.0
    matrix[-1, -2] = -1.0
    inverse = np.linalg.inv(matrix)

    buy_cutoff = HORIZON_YEARS - math.log((1.0 + BUY_COST) / (1.0 - SELL_COST)) / DRIFT
    sell_x = np.empty(STEPS + 1)
    buy_x = np.full(STEPS + 1, -np.inf)

    value = lower.copy()
    sell_x[STEPS] = x[-1]
    for k in range(STEPS - 1, -1, -1):
        slope = (value[2:] - value[:-2]) / (2.0 * h)
        nonlinear = (slope ** 2 + 2.0 * ey[1:-1] * slope) / value[1:-1]
        rhs = np.empty(GRID_POINTS)
        rhs[1:-1] = value[1:-1] / dt - variance * nonlinear + 2.0 * variance * ey[1:-1]
        rhs[0] = lower[0]
        rhs[-1] = -(ey[-1] - ey[-2])
        value = np.clip(inverse @ rhs, lower, upper)

        on_lower = value <= lower + TOLERANCE
        sell_run = GRID_POINTS if on_lower.all() else int(np.argmin(on_lower))
        sell_x[k] = x[sell_run - 1]

        on_upper = value >= upper - TOLERANCE
        if k * dt < buy_cutoff and on_upper[-1]:
            reversed_upper = on_upper[::-1]
            buy_run = GRID_POINTS if reversed_upper.all() else int(np.argmin(reversed_upper))
            buy_x[k] = x[GRID_POINTS - buy_run]

    return sell_x, buy_x


def _wealth_ceiling(buy_x: np.ndarray) -> float:
    integrand = np.zeros(len(buy_x))
    finite = np.isfinite(buy_x)
    xb = buy_x[finite]
    numerator = (DRIFT * (1.0 + BUY_COST) * xb
                 + (DRIFT + 0.5 * VOL ** 2) * (1.0 + BUY_COST) ** 2)
    integrand[finite] = numerator / (xb + 1.0 + BUY_COST) ** 2
    b = float(np.trapezoid(integrand, dx=1.0 / SESSIONS_PER_YEAR))
    k_factor = math.exp(2.0 * b)
    return (TARGET_WEALTH - k_factor) / (1.0 - k_factor)


SELL_X, BUY_X = _solve_boundaries()
CEILING = _wealth_ceiling(BUY_X)


def _band(k: int, wealth: float) -> tuple[float, float]:
    """Lower and upper exposure limits, in wealth units, at time step k."""
    gap = CEILING - wealth
    if gap <= 0.0 or wealth <= 0.0:
        return 0.0, 0.0
    xb = float(BUY_X[k])
    xs = float(SELL_X[k])
    low = gap / (-xb - 1.0) if math.isfinite(xb) else 0.0
    high = gap / (-xs - 1.0)
    return low, high


def _capped(exposure: float, wealth: float) -> float:
    return max(min(exposure, MAX_EXPOSURE * wealth), 0.0)


def _cycle_start_year(date: pd.Timestamp) -> int:
    year = date.year
    last_session = pd.Timestamp(year=year, month=12, day=31)
    while last_session.day_of_week >= 5:
        last_session -= pd.Timedelta(days=1)
    if year % 2 == 1:
        return year if date >= last_session else year - 2
    return year - 1


class Strategy(BaseStrategy):
    universe = ["GC=F"]
    rebalance = "D"
    lookback = 520

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        year_end = pd.Timestamp(year=_cycle_start_year(ctx.date), month=12, day=31)
        start = int(prices.index.searchsorted(year_end, side="right")) - 1
        if start < 0:
            return {TICKER: 0.0}

        close = prices[TICKER].iloc[start:].to_numpy(dtype=float)
        returns = (close[1:] / close[:-1] - 1.0).tolist()

        wealth = 1.0
        exposure = _capped(_band(0, wealth)[0], wealth)
        moved = False
        for n, r in enumerate(returns, start=1):
            wealth += exposure * r
            drifted = exposure * (1.0 + r)
            low, high = _band(min(n, STEPS), wealth)
            exposure = _capped(min(max(drifted, low), high), wealth)
            moved = exposure != drifted

        cycle_start = len(returns) == 0
        missing = TICKER not in ctx.holdings and exposure > 0.0
        if not (cycle_start or moved or missing):
            return None
        weight = exposure / wealth if wealth > 0.0 else 0.0
        return {TICKER: float(weight)}
