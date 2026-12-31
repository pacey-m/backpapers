"""Volatility-managed stock momentum (mean-variance mix).

Paper: DeMiguel, V., Martin-Utrera, A. and Uppal, R. (2024), "A Multifactor
Perspective on Volatility-Managed Portfolios", The Journal of Finance.
doi:10.1111/jofi.13395

Rules (meta.json "rules"):
1. At each month-end t, take the S&P 500 members with a month-end close at both
   t-12 and t-1 and a close at t. Rank them on the return from the month-end
   close t-12 to the month-end close t-1, which skips the latest month.
2. The momentum portfolio x(t) is long the top 30% of ranked stocks and short
   the bottom 30% (30/70 breakpoints are our choice). Stocks are equal-weighted
   in each leg (our choice, no market values available), with $1 long and $1
   short.
3. Rebuild the factor's past from the price history supplied on the decision
   date. For every earlier month-end s with enough data, form x(s) by the same
   ranking and hold it buy-and-hold through month s+1. Each day, the factor
   return is the long leg's daily return minus the short leg's. The monthly
   return f(s+1) is the long leg's month return minus the short leg's month
   return.
4. For each month-end s, v(s) is the sample variance of the factor's daily
   returns within month s (the returns of x(s-1)). The managed factor return for
   month s+1 is c * f(s+1) / v(s). The constant c makes the managed series have
   the same standard deviation as the unmanaged series over the estimation
   window.
5. Trading costs inside the optimisation: the exposure at s is
   theta(s) = a + b * c / v(s), and the stock weights are theta(s) * x(s). The
   trade at s+1 is theta(s+1)*x(s+1) minus the drifted weights
   theta(s)*x(s)*(1 + each stock's month-(s+1) return), netted stock by stock.
   The cost term TC(a,b) is the window average of 0.0005 times the sum of
   absolute trades (the flat 5 bp is our choice).
6. Over an expanding window of all usable months in the supplied history (at
   least 9 managed-factor months, our choice), choose a >= 0 and b >= 0. They
   maximise mean(theta(s)*f(s+1)) - TC(a,b) - (5/2) * variance(theta(s)*f(s+1)),
   using monthly returns and risk aversion 5. The non-negativity of a and b is
   our reading of the paper.
7. At month-end t, set theta = a + b * c / v(t), capped at 1 so that gross
   exposure is at most 2 (our choice, engine limit). Give each winner
   +theta/N_long and each loser -theta/N_short, and leave the rest in cash. If a
   and b are both zero, or there are too few months, hold nothing. Rebalance
   monthly.

Implementation notes
* Month-end closes are the rows of the last session of each calendar month in
  the window; the decision date is the current month-end. (On the engine's one
  forced initial decision, which is not a month-end, the latest close stands in.)
* Each leg has floor(0.3 * eligible stocks) names. Ties are broken by ticker.
* A leg's buy-and-hold value is the mean of P_d / P_formation over its stocks.
  A price missing inside the holding month is forward-filled. Drifted stock
  weights are x_i(s) * (1 + r_i), without renormalising.
* An observation s uses v(s), x(s), f(s+1) and the trade into x(s+1), with
  s+1 <= t. Variances and standard deviations use ddof=1.
* lookback = 500 sessions, about the most the index price history allows at the
  start. The "expanding window" is therefore all months within those 500 rows,
  usually 10 observations.
* The optimiser works on a and bb = b * c * mean(1/v), which puts both variables
  on a similar scale. The objective is concave, so a nested ternary search finds
  the maximum. The search range [0, 100] is a numerical bound only. Values below
  ZERO_TOL count as zero.
* The cap on theta is set a hair below 1 so that rounding cannot push gross
  exposure above 2.
"""
from __future__ import annotations

from typing import Callable

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION_MONTHS = 12
LEG_TENTHS = 3               # 30% of ranked stocks in each leg
MIN_MONTHS = 9
COST_RATE = 0.0005
RISK_AVERSION = 5.0
MAX_THETA = 1.0 - 1e-9
SEARCH_MAX = 100.0
SEARCH_STEPS = 45
ZERO_TOL = 1e-4


def _momentum_portfolio(past: np.ndarray, recent: np.ndarray, now: np.ndarray) -> np.ndarray | None:
    """x(s): +1/n on winners, -1/n on losers; None if the legs would be empty."""
    eligible = np.flatnonzero(np.isfinite(past) & np.isfinite(recent) & np.isfinite(now))
    n = (LEG_TENTHS * len(eligible)) // 10
    if n == 0:
        return None
    momentum = recent[eligible] / past[eligible] - 1.0
    # Columns are sorted by ticker, so a stable sort breaks ties by ticker.
    order = eligible[np.argsort(momentum, kind="stable")]
    x = np.zeros(len(now))
    x[order[:n]] = -1.0 / n
    x[order[-n:]] = 1.0 / n
    return x


def _argmax(func: Callable[[float], float]) -> float:
    """Ternary search for the maximum of a concave function on [0, SEARCH_MAX]."""
    low, high = 0.0, SEARCH_MAX
    for _ in range(SEARCH_STEPS):
        left = low + (high - low) / 3.0
        right = high - (high - low) / 3.0
        if func(left) < func(right):
            low = left
        else:
            high = right
    return 0.5 * (low + high)


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 500

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        tickers = sorted(prices.columns)
        values = prices[tickers].to_numpy(dtype=float)

        months = prices.index.to_period("M")
        month_ends = np.flatnonzero(np.append(months[1:] != months[:-1], True))
        t = len(month_ends) - 1

        # x(s) for every month-end with enough history, including t.
        x: dict[int, np.ndarray] = {}
        for s in range(FORMATION_MONTHS, t + 1):
            portfolio = _momentum_portfolio(
                values[month_ends[s - FORMATION_MONTHS]],
                values[month_ends[s - 1]],
                values[month_ends[s]],
            )
            if portfolio is not None:
                x[s] = portfolio

        # Hold each x(s) buy-and-hold through month s+1.
        f: dict[int, float] = {}                 # f[s] is the return f(s+1)
        v: dict[int, float] = {}                 # v[s] is the daily variance in month s
        drifted: dict[int, np.ndarray] = {}      # x(s) * (1 + month-(s+1) return)
        for s, portfolio in x.items():
            if s == t:
                continue
            block = pd.DataFrame(values[month_ends[s]:month_ends[s + 1] + 1]).ffill().to_numpy()
            growth = block / block[0]
            longs = portfolio > 0.0
            shorts = portfolio < 0.0
            long_value = growth[:, longs].mean(axis=1)
            short_value = growth[:, shorts].mean(axis=1)
            daily = long_value[1:] / long_value[:-1] - short_value[1:] / short_value[:-1]
            if len(daily) < 2:
                continue
            f[s] = float(long_value[-1] - short_value[-1])
            v[s + 1] = float(daily.var(ddof=1))
            held = longs | shorts
            end_weights = np.zeros(len(tickers))
            end_weights[held] = portfolio[held] * growth[-1, held]
            drifted[s] = end_weights

        observations = [
            s for s in sorted(f)
            if v.get(s, 0.0) > 0.0 and v.get(s + 1, 0.0) > 0.0 and s + 1 in x
        ]
        if len(observations) < MIN_MONTHS or t not in x or v.get(t, 0.0) <= 0.0:
            return {}

        returns = np.array([f[s] for s in observations])
        variance = np.array([v[s] for s in observations])
        next_variance = np.array([v[s + 1] for s in observations])

        unscaled_std = float((returns / variance).std(ddof=1))
        if unscaled_std <= 0.0:
            return {}
        c = float(returns.std(ddof=1)) / unscaled_std
        if c <= 0.0:
            return {}

        # theta(s) = a + b * c / v(s) = a + bb * q(s), with bb = b * scale.
        scale = float((c / variance).mean())
        q = c / variance / scale
        q_next = c / next_variance / scale
        q_now = c / v[t] / scale

        # Trade at s+1 = a * trade_a + bb * trade_b, netted stock by stock.
        trade_a = np.concatenate([x[s + 1] - drifted[s] for s in observations])
        trade_b = np.concatenate(
            [q_next[i] * x[s + 1] - q[i] * drifted[s] for i, s in enumerate(observations)]
        )
        active = (trade_a != 0.0) | (trade_b != 0.0)
        trade_a = trade_a[active]
        trade_b = trade_b[active]

        managed = q * returns
        mean_a = float(returns.mean())
        mean_b = float(managed.mean())
        cov = np.cov(np.vstack([returns, managed]), ddof=1)
        var_aa, var_ab, var_bb = float(cov[0, 0]), float(cov[0, 1]), float(cov[1, 1])
        n_obs = len(observations)

        def objective(a: float, bb: float) -> float:
            mean = a * mean_a + bb * mean_b
            risk = a * a * var_aa + 2.0 * a * bb * var_ab + bb * bb * var_bb
            cost = COST_RATE * float(np.abs(a * trade_a + bb * trade_b).sum()) / n_obs
            return mean - cost - 0.5 * RISK_AVERSION * risk

        def best_bb(a: float) -> float:
            return _argmax(lambda bb: objective(a, bb))

        a = _argmax(lambda value: objective(value, best_bb(value)))
        bb = best_bb(a)
        a = a if a > ZERO_TOL else 0.0
        bb = bb if bb > ZERO_TOL else 0.0

        theta = min(a + bb * q_now, MAX_THETA)
        if theta <= 0.0:
            return {}

        current = x[t]
        return {
            ticker: float(theta * current[i])
            for i, ticker in enumerate(tickers)
            if current[i] != 0.0
        }
