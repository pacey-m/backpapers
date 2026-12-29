"""Structural-break-reset 20/50 EMA crossover on the NIFTY 50.

Paper: Shah, N. (2026), "Structural Break-Adjusted Moving Averages: Evaluating
Exponential Trend-Following Rules Across Pre- and Post-Pandemic NIFTY 50
Regimes", International Journal of Creative and Open Research in Engineering
and Management 2(12), 1-9. doi:10.55041/ijcope.v2i12.073

Rules (meta.json "rules"):
1. On every session, take the NIFTY 50 (^NSEI) daily closes up to and including
   that date, using at most the latest 700 sessions, and let y be the natural
   log of the close.
2. For each number of breaks K = 1, 2, 3 and 4, use dynamic programming to split
   y into K+1 consecutive segments, each with its own least-squares intercept
   and linear time trend, choosing the break positions that minimise the total
   sum of squared residuals. Each segment must have at least 63 sessions. A
   break date is the first session of a new segment.
3. Select K by the smallest BIC = n ln(SSR/n) + [2(K+1) + K] ln(n), where n is
   the number of observations in the window and SSR is the total for that K.
4. Check each selected break with a Chow F-test on y, comparing one linear trend
   with two separate trends over up to 126 sessions before the break and up to
   126 sessions from the break onward (cut off at the decision date). A break
   counts only if its p-value is below 0.05.
5. Take the latest break that passes the test. Restart the 20-day and 50-day
   EMAs of the NIFTY 50 close at that break date: both start at that day's close
   and then follow EMA_t = a*P_t + (1-a)*EMA_(t-1), with a = 2/(N+1), using
   only closes from the break onward. If no break passes, run both EMAs from the
   start of the window.
6. Set the INDY weight to 100% if the 20-day EMA is above the 50-day EMA, and to
   0% (cash) otherwise. The index itself always has weight 0.
7. Decide daily at the close; any change in position is traded at the next
   session's close.

Implementation notes
* Missing ^NSEI values in the window are dropped, so "sessions" are the rows
  with an index close (a forward-filled NSE holiday counts as a session).
* At least 315 observations (five segments of 63) are required; with fewer the
  position is cash.
* The time regressor is the local index 0..n-1. The SSR of every admissible
  segment comes from prefix sums and feeds both the DP and the Chow tests.
* Chow test with 2 parameters per trend: the p-value of F(2, m-4) has the closed
  form (1 + 2F/(m-4)) ** (-(m-4)/2), where m is the pooled number of sessions.
* Equal EMAs mean cash.
* None is returned when INDY is already in the wanted state, so a held position
  is not traded again. Everything is recomputed on each call; no state is kept.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL = "^NSEI"
TRADED = "INDY"
WINDOW = 700
MAX_BREAKS = 4
MIN_SEGMENT = 63
MIN_OBS = (MAX_BREAKS + 1) * MIN_SEGMENT
CHOW_SIDE = 126
ALPHA = 0.05
FAST_SPAN = 20
SLOW_SPAN = 50


def segment_ssr(y: np.ndarray) -> np.ndarray:
    """Matrix whose [i, j] entry is the linear-trend SSR of y[i:j] (inf if too short)."""
    n = len(y)
    t = np.arange(n, dtype=float)
    z = y - y.mean()  # centring leaves the SSR unchanged and improves precision
    sum_y = np.concatenate(([0.0], np.cumsum(z)))
    sum_yy = np.concatenate(([0.0], np.cumsum(z * z)))
    sum_ty = np.concatenate(([0.0], np.cumsum(t * z)))

    start = np.arange(n + 1)[:, None]
    end = np.arange(n + 1)[None, :]
    valid = end - start >= MIN_SEGMENT
    length = np.where(valid, end - start, MIN_SEGMENT).astype(float)

    seg_y = sum_y[None, :] - sum_y[:, None]
    seg_yy = sum_yy[None, :] - sum_yy[:, None]
    seg_ty = sum_ty[None, :] - sum_ty[:, None]
    s_yy = seg_yy - seg_y ** 2 / length
    s_ty = seg_ty - (start + end - 1) / 2.0 * seg_y
    s_tt = length * (length ** 2 - 1.0) / 12.0
    ssr = np.maximum(s_yy - s_ty ** 2 / s_tt, 0.0)
    return np.where(valid, ssr, np.inf)


def select_breaks(cost: np.ndarray) -> list[int]:
    """Break positions (first index of each new segment) of the BIC-best K."""
    n = cost.shape[0] - 1
    columns = np.arange(n + 1)
    best = cost[0, :]
    back: list[np.ndarray] = []
    best_bic = math.inf
    best_k = 0
    for k in range(1, MAX_BREAKS + 1):
        total = best[:, None] + cost
        previous = np.argmin(total, axis=0)
        best = total[previous, columns]
        back.append(previous)
        ssr = max(float(best[n]), float(np.finfo(float).tiny))
        bic = n * math.log(ssr / n) + (2 * (k + 1) + k) * math.log(n)
        if bic < best_bic:
            best_bic = bic
            best_k = k

    breaks: list[int] = []
    position = n
    for previous in reversed(back[:best_k]):
        position = int(previous[position])
        breaks.append(position)
    return sorted(breaks)


def chow_passes(cost: np.ndarray, position: int) -> bool:
    """True if the Chow test at ``position`` has a p-value below ALPHA."""
    n = cost.shape[0] - 1
    low = max(position - CHOW_SIDE, 0)
    high = min(position + CHOW_SIDE, n)
    pooled = float(cost[low, high])
    split = float(cost[low, position]) + float(cost[position, high])
    dof = high - low - 4
    if split <= 0.0:
        return pooled > 0.0
    f_stat = max((pooled - split) / 2.0, 0.0) / (split / dof)
    p_value = (1.0 + 2.0 * f_stat / dof) ** (-dof / 2.0)
    return p_value < ALPHA


def trend_is_up(close: pd.Series) -> bool:
    """True if the fast EMA is above the slow EMA after the latest valid break."""
    cost = segment_ssr(np.log(close.to_numpy(dtype=float)))
    passing = [b for b in select_breaks(cost) if chow_passes(cost, b)]
    recent = close.iloc[max(passing, default=0):]
    fast = recent.ewm(span=FAST_SPAN, adjust=False).mean().iloc[-1]
    slow = recent.ewm(span=SLOW_SPAN, adjust=False).mean().iloc[-1]
    return bool(fast > slow)


class Strategy(BaseStrategy):
    universe = ["^NSEI", "INDY"]
    rebalance = "D"
    lookback = WINDOW

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        close = prices[SIGNAL].dropna()
        want_long = len(close) >= MIN_OBS and trend_is_up(close)
        if want_long == (TRADED in ctx.holdings):
            return None
        return {TRADED: 1.0 if want_long else 0.0}
