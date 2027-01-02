"""Quarterly return-minus-volatility optimisation across asset classes (moderate).

Paper: DiLellio, J. A. and Stanley, D. J. (2011), "ETF trading strategies to
enhance client wealth maximization", Financial Services Review 20, 145-163.
doi:10.61190/fsr.v20i2.4698

Rules (meta.json "rules"):
1. Candidates, in this order: SPY, EFA, EEM, DBC, MDY, AGG, IWM, XLY, XLP, XLE,
   XLF, XLV, XLI, XLB, XLK, XLU, a short S&P 500 position (its daily returns and
   price change are the negatives of SPY's), and IYR.
2. Trade once per quarter: decide on the last session of March, June, September
   and December (calendar quarters are our choice) and make no change at other
   month-ends.
3. A candidate is eligible only with at least six months of price history, taken
   as 127 daily closes; all statistics below use the last 126 daily returns up to
   the decision date (using six months as the estimation window is our choice).
4. Correlation screen: compute correlations of daily returns over those 126
   sessions. Go through the candidates in the listed order and keep one only if
   its correlation with every candidate already kept is below 0.80, using the
   signed correlation (the order and the signed value are our choice).
5. Inputs for the kept candidates: each one's total price change over the 126
   sessions (last adjusted close divided by the close 126 sessions earlier,
   minus 1), and the sample covariance matrix of their daily returns.
6. Choose weights w that maximise the sum of w times total price change, minus
   the standard deviation of the portfolio's daily return (square root of
   w' Cov w). Return and risk each get a coefficient of 1, with no annualising or
   rescaling of either (this reading of the units is our choice).
7. Each weight is between 0 and 15%, and the weights sum to 100% (full
   investment is our choice). If fewer than seven candidates are kept, each gets
   15% and the rest stays in cash (our choice).
8. The SPY position is the SPY weight minus the short S&P 500 weight, so it can
   be negative; every other ETF is held long at its weight. Hold these target
   weights until the next quarterly decision.

Implementation notes
* Returns are simple daily returns of adjusted closes. Eligibility needs 127
  non-missing closes (and a non-zero return variance, so correlations exist).
* If nothing is held and the decision date is not a quarter-end (the engine's
  forced first decision), the portfolio is formed from data up to the last
  session of the previous calendar quarter, as it would have been held.
  lookback = 200 covers that session plus the 127 closes before it.
* The problem is concave over a capped simplex. It is solved by projected
  gradient ascent with a backtracking line search, starting from equal weights.
  The projection finds the shift by bisection.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SHORT_SPY = "SHORT_SPY"
CANDIDATES = [
    "SPY", "EFA", "EEM", "DBC", "MDY", "AGG", "IWM", "XLY", "XLP",
    "XLE", "XLF", "XLV", "XLI", "XLB", "XLK", "XLU", SHORT_SPY, "IYR",
]
QUARTER_END_MONTHS = (3, 6, 9, 12)
WINDOW = 126
MAX_CORRELATION = 0.80
MAX_WEIGHT = 0.15

# Solver settings
START_STEP = 10.0
MIN_STEP = 1e-10
MAX_ITERATIONS = 2000
TOLERANCE = 1e-12
BISECTIONS = 60
VARIANCE_FLOOR = 1e-16


def _project(v: np.ndarray) -> np.ndarray:
    """Closest point to v with 0 <= w <= MAX_WEIGHT and sum(w) = 1."""
    low = float(v.min()) - MAX_WEIGHT
    high = float(v.max())
    for _ in range(BISECTIONS):
        mid = 0.5 * (low + high)
        if float(np.clip(v - mid, 0.0, MAX_WEIGHT).sum()) > 1.0:
            low = mid
        else:
            high = mid
    return np.clip(v - 0.5 * (low + high), 0.0, MAX_WEIGHT)


def _objective(w: np.ndarray, change: np.ndarray, cov: np.ndarray) -> float:
    return float(change @ w) - math.sqrt(float(w @ cov @ w) + VARIANCE_FLOOR)


def _optimise(change: np.ndarray, cov: np.ndarray) -> np.ndarray:
    n = len(change)
    if n * MAX_WEIGHT <= 1.0:
        return np.full(n, MAX_WEIGHT)
    w = np.full(n, 1.0 / n)
    value = _objective(w, change, cov)
    for _ in range(MAX_ITERATIONS):
        gradient = change - cov @ w / math.sqrt(float(w @ cov @ w) + VARIANCE_FLOOR)
        step = START_STEP
        while step > MIN_STEP:
            trial = _project(w + step * gradient)
            move = trial - w
            trial_value = _objective(trial, change, cov)
            bound = value + float(gradient @ move) - float(move @ move) / (2.0 * step)
            if trial_value > value and trial_value >= bound:
                break
            step /= 2.0
        else:
            break
        gain = trial_value - value
        w, value = trial, trial_value
        if gain < TOLERANCE:
            break
    return w


class Strategy(BaseStrategy):
    universe = [
        "SPY", "EFA", "EEM", "DBC", "MDY", "AGG", "IWM", "XLY", "XLP",
        "XLE", "XLF", "XLV", "XLI", "XLB", "XLK", "XLU", "IYR",
    ]
    rebalance = "M"
    lookback = 200

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if ctx.is_month_end and ctx.date.month in QUARTER_END_MONTHS:
            return self._portfolio(prices)
        if ctx.holdings:
            return None
        quarter_start = ctx.date.to_period("Q").start_time
        return self._portfolio(prices.loc[prices.index < quarter_start])

    def _portfolio(self, history: pd.DataFrame) -> dict[str, float]:
        target = {t: 0.0 for t in self.universe}
        if len(history) < WINDOW + 1:
            return target
        closes = history.iloc[-(WINDOW + 1):]

        returns: dict[str, np.ndarray] = {}
        changes: dict[str, float] = {}
        for name in CANDIDATES:
            ticker = "SPY" if name == SHORT_SPY else name
            sign = -1.0 if name == SHORT_SPY else 1.0
            values = closes[ticker].to_numpy(dtype=float)
            if not np.isfinite(values).all():
                continue
            daily = sign * (values[1:] / values[:-1] - 1.0)
            if float(np.std(daily)) <= 0.0:
                continue
            returns[name] = daily
            changes[name] = sign * float(values[-1] / values[0] - 1.0)

        kept: list[str] = []
        for name in returns:
            if all(float(np.corrcoef(returns[name], returns[other])[0, 1]) < MAX_CORRELATION for other in kept):
                kept.append(name)
        if not kept:
            return target

        matrix = np.column_stack([returns[name] for name in kept])
        cov = np.atleast_2d(np.cov(matrix, rowvar=False, ddof=1))
        change = np.array([changes[name] for name in kept])

        for name, weight in zip(kept, _optimise(change, cov)):
            if name == SHORT_SPY:
                target["SPY"] -= float(weight)
            else:
                target[name] += float(weight)
        return {t: round(w, 10) for t, w in target.items()}
