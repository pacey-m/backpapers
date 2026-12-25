"""Tactical max-Sharpe allocation with property for a superannuation-style portfolio.

Paper: Reddy, W. (2016), "Evaluation of Australian industry superannuation fund
performance; asset allocation to property", Journal of Property Investment and
Finance. doi:10.1108/jpif-12-2015-0084

Rules (meta.json "rules"):
1. Decide only at the last session of March, June, September and December. At
   every other month-end return "no change".
2. Asset order and strategic weights: EWA 28%, URTH 24%, IEF 8%, BNDX 6%,
   VNQ 10%, BIL 4%, IGF 20%.
3. Weight bounds: EWA 18-38%, URTH 14-34%, IEF 0-18%, BNDX 0-16%, VNQ 0-25%,
   BIL 0-14%, IGF 10-30%. No short positions, and the weights sum to 100%.
4. Take the last 25 month-end adjusted closes (each the last session of its
   calendar month, including the decision date) and compute 24 simple monthly
   returns for each ETF.
5. Subtract BIL's monthly return from every ETF's monthly return to get excess
   returns (BIL's own excess return is zero). Compute the vector of mean excess
   returns and the sample covariance matrix (ddof=1) of the excess returns.
6. Find the weights within the bounds, summing to 100%, that maximise the Sharpe
   ratio: mean excess return of the portfolio divided by its standard deviation.
7. If the best portfolio found has a mean excess return of zero or less, use the
   strategic weights as the optimiser's target.
8. Apply a turnover limit. Let turnover be the sum of absolute differences
   between the target and the previous weights. If it exceeds 20%, set the new
   weights to previous + (target - previous) x 0.20 / turnover; otherwise use
   the target.
9. Previous weights are the portfolio's current holdings. At the first decision,
   when nothing is held, use the strategic weights as the previous weights.
10. If any of the seven ETFs lacks the 25 month-end closes, hold nothing until
    all have them. The portfolio is otherwise fully invested.

Implementation notes
* The engine's one forced initial decision (before reporting starts) is not a
  month-end. It is treated as the "first decision" of rule 9: if nothing is held
  then, the portfolio is set up, with the latest close standing in for that
  month's close. All later decisions follow rule 1.
* Current holdings are renormalised to sum to 1 before use as previous weights.
  The turnover-limited result is not re-clipped, so drifted holdings slightly
  outside the bounds can stay slightly outside them.
* The Sharpe ratio is maximised by projected gradient ascent with a backtracking
  step, starting from the strategic weights. If their mean excess return is not
  positive, it starts from the feasible portfolio with the highest mean excess
  return; if even that is not positive, rule 7 applies. The standard deviation
  is floored at 1e-8.
* lookback = 540 sessions always spans at least 25 calendar months.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

ASSETS = ["EWA", "URTH", "IEF", "BNDX", "VNQ", "BIL", "IGF"]
CASH = "BIL"
STRATEGIC = np.array([0.28, 0.24, 0.08, 0.06, 0.10, 0.04, 0.20])
LOWER = np.array([0.18, 0.14, 0.00, 0.00, 0.00, 0.00, 0.10])
UPPER = np.array([0.38, 0.34, 0.18, 0.16, 0.25, 0.14, 0.30])

MONTH_END_CLOSES = 25
MAX_TURNOVER = 0.20
QUARTER_END_MONTHS = (3, 6, 9, 12)

STD_FLOOR = 1e-8
MAX_ITER = 2000
BISECTIONS = 60
MIN_STEP = 1e-12
MAX_STEP = 1e4
ARMIJO = 1e-4


def _project(v: np.ndarray) -> np.ndarray:
    """Euclidean projection onto {LOWER <= w <= UPPER, sum w = 1}."""
    low = float(np.min(v - UPPER))
    high = float(np.max(v - LOWER))
    for _ in range(BISECTIONS):
        tau = 0.5 * (low + high)
        if float(np.clip(v - tau, LOWER, UPPER).sum()) > 1.0:
            low = tau
        else:
            high = tau
    return np.clip(v - 0.5 * (low + high), LOWER, UPPER)


def _sharpe(w: np.ndarray, mu: np.ndarray, cov: np.ndarray) -> float:
    std = float(np.sqrt(max(float(w @ cov @ w), 0.0)))
    return float(mu @ w) / max(std, STD_FLOOR)


def _gradient(w: np.ndarray, mu: np.ndarray, cov: np.ndarray) -> np.ndarray:
    std = float(np.sqrt(max(float(w @ cov @ w), 0.0)))
    if std <= STD_FLOOR:
        return mu / STD_FLOOR
    return mu / std - float(mu @ w) * (cov @ w) / std ** 3


def _max_return(mu: np.ndarray) -> np.ndarray:
    """Feasible portfolio with the highest mean excess return."""
    w = LOWER.copy()
    remaining = 1.0 - float(LOWER.sum())
    for i in np.argsort(-mu, kind="stable"):
        add = min(float(UPPER[i] - LOWER[i]), remaining)
        w[i] += add
        remaining -= add
    return w


def _max_sharpe(mu: np.ndarray, cov: np.ndarray) -> np.ndarray:
    w = STRATEGIC.copy()
    if float(mu @ w) <= 0.0:
        w = _max_return(mu)
        if float(mu @ w) <= 0.0:
            return STRATEGIC.copy()

    value = _sharpe(w, mu, cov)
    step = 1.0
    for _ in range(MAX_ITER):
        grad = _gradient(w, mu, cov)
        candidate = _project(w + step * grad)
        candidate_value = _sharpe(candidate, mu, cov)
        needed = value + ARMIJO * float(grad @ (candidate - w))
        if candidate_value > value and candidate_value >= needed:
            w, value = candidate, candidate_value
            step = min(step * 2.0, MAX_STEP)
        else:
            step *= 0.5
            if step < MIN_STEP:
                break

    if float(mu @ w) <= 0.0:
        return STRATEGIC.copy()
    return w


class Strategy(BaseStrategy):
    universe = ["EWA", "URTH", "IEF", "BNDX", "VNQ", "BIL", "IGF"]
    rebalance = "M"
    lookback = 540

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        quarter_end = ctx.is_month_end and ctx.date.month in QUARTER_END_MONTHS
        initial = not ctx.is_month_end and not ctx.holdings
        if not (quarter_end or initial):
            return None

        month_end = prices[ASSETS].groupby(prices.index.to_period("M")).last()
        window = month_end.iloc[-MONTH_END_CLOSES:]
        if len(window) < MONTH_END_CLOSES or bool(window.isna().any().any()):
            return {}

        returns = window.pct_change().iloc[1:]
        excess = returns.sub(returns[CASH], axis=0)
        mu = excess.mean().to_numpy(dtype=float)
        cov = excess.cov(ddof=1).to_numpy(dtype=float)
        target = _max_sharpe(mu, cov)

        held = np.array([float(ctx.holdings.get(t, 0.0)) for t in ASSETS])
        total = float(held.sum())
        previous = held / total if total > 0.0 else STRATEGIC.copy()

        turnover = float(np.abs(target - previous).sum())
        if turnover > MAX_TURNOVER:
            new = previous + (target - previous) * MAX_TURNOVER / turnover
        else:
            new = target

        return {t: float(w) for t, w in zip(ASSETS, new)}
