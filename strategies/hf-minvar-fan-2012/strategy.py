"""Gross-exposure-constrained minimum variance with intraday covariance.

Paper: Fan, J., Li, Y. and Yu, K. (2012), "Vast Volatility Matrix Estimation Using
High-Frequency Data for Portfolio Selection", Journal of the American Statistical
Association. doi:10.1080/01621459.2012.656041

Rules (meta.json "rules"):
1. Decide once per session, 15 minutes before the close, using 15-minute bars;
   orders fill one minute later.
2. Estimation window: the 10 most recent completed sessions before the decision
   day. The decision day's own bars are not used.
3. For each of these sessions and each ETF, compute 15-minute log returns: the
   first return of the day is from the first bar's open to its close, and each
   later one is from the previous bar's close to the current bar's close.
   Overnight returns are excluded. A missing bar is treated as an unchanged
   price (zero return).
4. All ETFs are sampled on the same 15-minute grid. The daily covariance matrix
   is the sum of the outer products of the synchronised return vectors over the
   10 sessions, divided by 10, without subtracting a mean.
5. If the matrix has eigenvalues below a tiny positive floor (1e-10), raise them
   to that floor.
6. Choose the weights that minimise portfolio variance w' S w, subject to the
   weights summing to 1 and the sum of their absolute values being at most 1.6
   (so at most 130% long and 30% short). There are no individual position limits
   and no expected-return input.
7. Trade to these weights every session. The portfolio is always fully invested;
   there is no timing signal and no cash allocation.
8. If fewer than 10 completed sessions are available, or any ETF has no bars in
   one of them, leave the positions unchanged.

Implementation notes
* A regular session has 26 bars of 15 minutes, so lookback = 300 bars always
  holds the 10 previous sessions in full plus the decision day's bars.
  Early-close sessions have fewer bars; whatever bars they have are used.
* If an ETF has no bar yet in a session, those returns are zero, and its first
  available bar of that session is measured from its own open to its close.
* The optimisation is solved by accelerated projected gradient (FISTA) with a
  restart when the momentum points uphill, starting from equal weights. S is
  divided by its mean diagonal for numerical stability, which does not change
  the minimiser.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 10
EIGEN_FLOOR = 1e-10
MAX_GROSS = 1.6
MAX_ITERATIONS = 5000
TOLERANCE = 1e-9


def _session_returns(open_day: pd.DataFrame, close_day: pd.DataFrame) -> np.ndarray:
    """15-minute log returns of one session (rows = bars, columns = ETFs)."""
    filled = close_day.ffill()
    previous = filled.shift(1)
    previous = previous.where(previous.notna(), open_day)
    return np.log(filled / previous).fillna(0.0).to_numpy(dtype=float)


def _threshold_part(values: np.ndarray, total: float) -> np.ndarray:
    """max(values - a, 0), with a chosen so that the result sums to ``total``."""
    ordered = np.sort(values)[::-1]
    thresholds = (np.cumsum(ordered) - total) / np.arange(1, len(ordered) + 1)
    last = np.nonzero(ordered > thresholds)[0][-1]
    return np.maximum(values - thresholds[last], 0.0)


def _project(x: np.ndarray) -> np.ndarray:
    """Euclidean projection onto {sum w = 1, sum |w| <= MAX_GROSS}."""
    shifted = x - (x.sum() - 1.0) / len(x)
    if np.abs(shifted).sum() <= MAX_GROSS:
        return shifted
    longs = _threshold_part(x, (1.0 + MAX_GROSS) / 2.0)
    shorts = _threshold_part(-x, (MAX_GROSS - 1.0) / 2.0)
    return longs - shorts


def _min_variance(cov: np.ndarray) -> np.ndarray:
    """Minimum-variance weights under the budget and gross-exposure limits."""
    scaled = cov / np.mean(np.diag(cov))
    step = 1.0 / (2.0 * np.linalg.eigvalsh(scaled)[-1])
    w = np.full(len(scaled), 1.0 / len(scaled))
    point = w
    momentum = 1.0
    for _ in range(MAX_ITERATIONS):
        new_w = _project(point - step * 2.0 * (scaled @ point))
        change = new_w - w
        if np.max(np.abs(change)) < TOLERANCE:
            return new_w
        if np.dot(point - new_w, change) > 0.0:
            momentum = 1.0
            point = new_w
        else:
            next_momentum = (1.0 + math.sqrt(1.0 + 4.0 * momentum ** 2)) / 2.0
            point = new_w + (momentum - 1.0) / next_momentum * change
            momentum = next_momentum
        w = new_w
    return w


class Strategy(BaseStrategy):
    universe = ["SPY", "QQQ", "IWM", "EFA", "EEM", "VNQ",
                "TLT", "IEF", "LQD", "HYG", "GLD", "DBC"]
    rebalance = "I"
    decision_times = ["close-15"]
    bar = "15Min"
    fields = ["open", "close"]
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        days = prices.index.date
        today = ctx.date.date()
        sessions = sorted(set(days[days < today]))[-WINDOW:]
        if len(sessions) < WINDOW:
            return None

        opens = prices["open"][self.universe]
        closes = prices["close"][self.universe]
        blocks = []
        for session in sessions:
            in_session = days == session
            close_day = closes.loc[in_session]
            if not close_day.notna().any().all():
                return None
            blocks.append(_session_returns(opens.loc[in_session], close_day))

        returns = np.vstack(blocks)
        cov = returns.T @ returns / WINDOW
        values, vectors = np.linalg.eigh(cov)
        cov = (vectors * np.maximum(values, EIGEN_FLOOR)) @ vectors.T
        cov = (cov + cov.T) / 2.0

        solution = _min_variance(cov)
        return {t: float(x) for t, x in zip(self.universe, solution)}
