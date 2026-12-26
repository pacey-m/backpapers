"""Minimum-variance allocation with Fourier (Malliavin-Mancino) intraday covariances.

Paper: Allaj, E. and Mancino, M. E. (2019), "On asset-allocation and
high-frequency data: are there financial gains from using different covariance
estimators?", Communications in Statistics - Simulation and Computation.
doi:10.1080/03610918.2019.1643882

Rules (meta.json "rules"):
1. Universe: SPY, TLT and GLD. Use 1-minute regular-hours bars. Decide once a day
   one minute before the close ("close-1"), so the orders fill at that day's close.
2. For each session and each ETF, compute 1-minute log returns from consecutive
   bar closes. The first return of the session runs from the first bar's open to
   its close. Overnight returns are excluded. Only bars completed by the decision
   time are used.
3. Give each return a time t = 2*pi*m/M, where m is the number of minutes from the
   session open to the end of that bar and M is the largest such m among the three
   ETFs' available bars that session.
4. For each session and ETF i, compute the Fourier coefficients d_i(k) = sum over
   that session's returns r of r * exp(-1j*k*t), for every integer k from -60 to 60.
5. The session covariance between ETFs i and j is the real part of the sum over
   k = -60..60 of d_i(k) * conj(d_j(k)), divided by 121. This is the Fourier
   (Malliavin-Mancino) estimator with cutting frequency 60; variances are the
   case i = j.
6. The covariance forecast is the equal-weighted average of the session covariance
   matrices of the last 22 sessions, including the current one.
7. Target weights are the global minimum-variance weights
   w = inverse(S)*1 / (1' * inverse(S) * 1), where S is the forecast matrix. They
   sum to 1 and may be negative.
8. If the sum of absolute weights exceeds 2, scale all weights down proportionally
   so that it equals 2.
9. Rebalance to the new weights every session. Until 22 sessions of intraday data
   are available, or if S cannot be inverted, make no change (hold cash at the
   start).

Implementation notes
* No state is kept between calls: all 22 session matrices are recomputed from the
  bar window. lookback = 23 * 390 bars holds the current session, the 21 before it
  and one spare full session.
* A session in which any ETF has no bars is skipped, and the forecast uses the
  last 22 sessions that have bars for all three. When the window is full, its
  oldest session may be cut off, so it is never used.
* The session open is 09:30 Eastern. A missing minute is not filled: the next
  return spans the gap and is stamped at the later bar's end.
* Because t = 2*pi*m/M with integer m, d(k) is exactly the length-M discrete
  Fourier transform of the returns placed at position m mod M (read at k mod M).
* A matrix without full rank counts as one that cannot be inverted.
* The gross cap is applied with a negligible margin so that floating-point
  rounding cannot push the gross exposure above 2.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKERS = ["SPY", "TLT", "GLD"]
CUTOFF = 60
FREQUENCIES = np.arange(-CUTOFF, CUTOFF + 1)
SESSIONS = 22
OPEN_MINUTE = 9 * 60 + 30
BARS_PER_SESSION = 390
MAX_GROSS = 2.0
ROUNDING_MARGIN = 1e-12


def session_covariance(
    opens: np.ndarray, closes: np.ndarray, minutes: np.ndarray
) -> np.ndarray | None:
    """Fourier covariance matrix of one session; None if an ETF has no bars."""
    available = np.isfinite(closes) & (closes > 0.0)
    if not available.any(axis=0).all():
        return None
    length = int(minutes[available.any(axis=1)].max())
    returns = np.zeros((length, len(TICKERS)))
    for i in range(len(TICKERS)):
        rows = available[:, i]
        close = closes[rows, i]
        first_open = opens[rows, i][0]
        if not (np.isfinite(first_open) and first_open > 0.0):
            first_open = close[0]
        previous = np.concatenate(([first_open], close[:-1]))
        returns[minutes[rows] % length, i] = np.log(close / previous)
    coefficients = np.fft.fft(returns, axis=0)[FREQUENCIES % length]
    return (coefficients.T @ coefficients.conj()).real / len(FREQUENCIES)


class Strategy(BaseStrategy):
    universe = ["SPY", "TLT", "GLD"]
    rebalance = "I"
    decision_times = ["close-1"]
    bar = "1Min"
    fields = ["open", "close"]
    lookback = (SESSIONS + 1) * BARS_PER_SESSION

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        opens = prices["open"][TICKERS].to_numpy(dtype=float)
        closes = prices["close"][TICKERS].to_numpy(dtype=float)
        index = prices.index
        minutes = np.asarray(index.hour * 60 + index.minute, dtype=int) - OPEN_MINUTE

        days = index.normalize()
        starts = np.flatnonzero(np.concatenate(([True], np.asarray(days[1:] != days[:-1]))))
        ends = np.append(starts[1:], len(index))
        # The oldest session of a full window may be truncated.
        first_usable = 1 if len(index) >= self.lookback else 0

        matrices: list[np.ndarray] = []
        for s in range(len(starts) - 1, first_usable - 1, -1):
            window = slice(starts[s], ends[s])
            matrix = session_covariance(opens[window], closes[window], minutes[window])
            if matrix is not None:
                matrices.append(matrix)
            if len(matrices) == SESSIONS:
                break
        if len(matrices) < SESSIONS:
            return None

        forecast = np.mean(np.stack(matrices), axis=0)
        if not np.isfinite(forecast).all() or np.linalg.matrix_rank(forecast) < len(TICKERS):
            return None
        solved = np.linalg.solve(forecast, np.ones(len(TICKERS)))
        total = float(solved.sum())
        if not np.isfinite(total) or total <= 0.0:
            return None

        target = solved / total
        gross = float(np.abs(target).sum())
        if gross > MAX_GROSS:
            target = target * (MAX_GROSS / gross) * (1.0 - ROUNDING_MARGIN)
        return {ticker: float(weight) for ticker, weight in zip(TICKERS, target)}
