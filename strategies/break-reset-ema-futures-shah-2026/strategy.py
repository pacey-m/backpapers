"""Break-reset 20/50 EMA trend on bond, commodity and currency futures.

Paper: Shah, N. (2026), "Structural Break-Adjusted Moving Averages: Evaluating
Exponential Trend-Following Rules Across Pre- and Post-Pandemic NIFTY 50
Regimes", International Journal of Creative and Open Research in Engineering
and Management 2(12), 1-9. doi:10.55041/ijcope.v2i12.073

Rules (meta.json "rules"):
1. Each day, for each of the twelve futures separately, take the natural log of
   the back-adjusted daily closes over the trailing window of up to 700 sessions
   ending on the decision date. Model it as a piecewise linear trend in time,
   each segment having its own intercept and slope. A market with fewer than 252
   closes gets zero weight.
2. For each number of breaks K = 1, 2, 3 and 4, use dynamic programming to find
   the break dates that minimise the total sum of squared residuals over all K+1
   segments. Every segment must have at least 63 sessions. A break date is the
   first session of a new segment.
3. Choose the K with the lowest BIC = n ln(SSR/n) + [(K+1)*2 + K] ln(n), where
   n is the number of sessions in the window and SSR is the total sum of squared
   residuals.
4. Test each selected break with a local Chow F-test on the log-linear trend.
   Use up to 126 sessions before the break and up to 126 sessions from the break
   onward, truncated at the window's ends.
   F = ((SSR_pooled - SSR_split)/2) / (SSR_split/(m-4)), with m the number of
   sessions used. Keep the break only if its p-value,
   (1 + 2F/(m-4))^(-(m-4)/2), is below 0.0001.
5. Compute the 20-day and 50-day EMAs of the closing price recursively,
   EMA_t = a*P_t + (1-a)*EMA_(t-1), with a = 2/(N+1). Restart both at the latest
   kept break date, setting each equal to that day's close, so no earlier price
   enters. If no break is kept, start both at the first close of the window.
6. A market is long when its 20-day EMA is strictly above its 50-day EMA on the
   decision date. Otherwise it is flat, with no short position.
7. Give each long market a notional weight of 1/12 of NAV and each flat market
   zero; unused slices are not redistributed. Decide daily at the close; the
   order executes at the next session's close.

Implementation notes
* A market's window is its non-missing, positive closes among the last 700 rows.
  Missing and non-positive values are dropped from both the trend fit and the
  EMAs, and n counts the closes that remain.
* Segment SSRs come from cumulative sums (y and t are centred for numerical
  stability; tiny negative SSRs are clipped to 0). Only admissible segments are
  evaluated. A K that does not fit in the window has an infinite SSR.
* BIC ties go to the smaller K.
* The Chow window [b-126, b+126) is clipped to the data window only, not to
  neighbouring breaks. If SSR_split is 0, the break is kept only if
  SSR_pooled > 0.
* The reset uses the latest selected break that passes the Chow test, even if a
  later selected break failed it.
* The index tables depend only on n and are shared by the markets within one
  call. No state is kept between calls.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 700
MIN_CLOSES = 252
MIN_SEGMENT = 63
MAX_BREAKS = 4
CHOW_SIDE = 126
P_VALUE_CUTOFF = 0.0001
FAST_SPAN = 20
SLOW_SPAN = 50
SLICE = 1.0 / 12.0

Terms = tuple[np.ndarray, np.ndarray, np.ndarray]
Sums = tuple[np.ndarray, np.ndarray, np.ndarray]


def _line_terms(start, end, n: int) -> Terms:
    """x-only terms of a line fit on the segments [start, end) of n sessions."""
    length = np.asarray(end - start, dtype=float)
    inv_len = 1.0 / length
    t_mean = np.asarray(start + end - n, dtype=float) / 2.0
    inv_stt = 12.0 / (length * (length * length - 1.0))
    return inv_len, t_mean, inv_stt


def _ssr(sums: Sums, start, end, terms: Terms) -> np.ndarray:
    """Sum of squared residuals of a separate linear trend on each [start, end)."""
    y_sum, yy_sum, ty_sum = sums
    inv_len, t_mean, inv_stt = terms
    sy = y_sum[end] - y_sum[start]
    s_yy = yy_sum[end] - yy_sum[start] - sy * sy * inv_len
    s_ty = ty_sum[end] - ty_sum[start] - t_mean * sy
    return np.maximum(s_yy - s_ty * s_ty * inv_stt, 0.0)


@dataclass(frozen=True)
class _Grid:
    """Admissible segments for a window of n sessions.

    ``cand`` holds the admissible break positions. Middle segments run from
    candidate ``prev_idx`` to a later candidate at least MIN_SEGMENT away,
    grouped by end candidate; group r ends at candidate r + MIN_SEGMENT, starts
    at candidates 0..r and begins at ``offsets[r]``.
    """

    cand: np.ndarray
    prev_idx: np.ndarray
    offsets: np.ndarray
    mid_start: np.ndarray
    mid_end: np.ndarray
    mid_terms: Terms
    first_start: np.ndarray
    first_terms: Terms
    last_end: np.ndarray
    last_terms: Terms


def _build_grid(n: int) -> _Grid:
    cand = np.arange(MIN_SEGMENT, n - MIN_SEGMENT + 1)
    groups = len(cand) - MIN_SEGMENT
    rows, prev_idx = np.tril_indices(groups)
    mid_start = cand[prev_idx]
    mid_end = cand[rows + MIN_SEGMENT]
    group_no = np.arange(groups)
    first_start = np.zeros_like(cand)
    last_end = np.full_like(cand, n)
    return _Grid(
        cand=cand,
        prev_idx=prev_idx,
        offsets=group_no * (group_no + 1) // 2,
        mid_start=mid_start,
        mid_end=mid_end,
        mid_terms=_line_terms(mid_start, mid_end, n),
        first_start=first_start,
        first_terms=_line_terms(first_start, cand, n),
        last_end=last_end,
        last_terms=_line_terms(cand, last_end, n),
    )


def _select_breaks(sums: Sums, grid: _Grid, n: int) -> list[int]:
    """Break positions (ascending) of the BIC-best K in 1..MAX_BREAKS."""
    mid = _ssr(sums, grid.mid_start, grid.mid_end, grid.mid_terms)
    last = _ssr(sums, grid.cand, grid.last_end, grid.last_terms)
    # layers[k][j]: least SSR of k + 1 segments ending just before cand[j].
    layers = [_ssr(sums, grid.first_start, grid.cand, grid.first_terms)]
    for _ in range(MAX_BREAKS - 1):
        layer = np.full(len(grid.cand), np.inf)
        layer[MIN_SEGMENT:] = np.minimum.reduceat(
            layers[-1][grid.prev_idx] + mid, grid.offsets
        )
        layers.append(layer)

    best_k = 0
    best_bic = math.inf
    for k in range(1, MAX_BREAKS + 1):
        total = float(np.min(layers[k - 1] + last))
        if not math.isfinite(total):
            continue
        params = (k + 1) * 2 + k
        bic = n * math.log(max(total, 1e-300) / n) + params * math.log(n)
        if bic < best_bic:
            best_k, best_bic = k, bic
    if best_k == 0:
        return []

    j = int(np.argmin(layers[best_k - 1] + last))
    breaks = [int(grid.cand[j])]
    for level in range(best_k - 1, 0, -1):
        r = j - MIN_SEGMENT
        start = int(grid.offsets[r])
        j = int(np.argmin(layers[level - 1][: r + 1] + mid[start : start + r + 1]))
        breaks.append(int(grid.cand[j]))
    return breaks[::-1]


def _passes_chow(sums: Sums, b: int, n: int) -> bool:
    lo = max(0, b - CHOW_SIDE)
    hi = min(n, b + CHOW_SIDE)
    pooled = float(_ssr(sums, lo, hi, _line_terms(lo, hi, n)))
    split = float(_ssr(sums, lo, b, _line_terms(lo, b, n))) + float(
        _ssr(sums, b, hi, _line_terms(b, hi, n))
    )
    if split <= 0.0:
        return pooled > 0.0
    dof = hi - lo - 4
    f_stat = max((pooled - split) / 2.0 / (split / dof), 0.0)
    p_value = (1.0 + 2.0 * f_stat / dof) ** (-dof / 2.0)
    return p_value < P_VALUE_CUTOFF


def _reset_position(closes: np.ndarray, grid: _Grid) -> int:
    """Position of the latest break that passes the Chow test, else 0."""
    n = len(closes)
    log_close = np.log(closes)
    y = log_close - log_close.mean()
    t = np.arange(n) - (n - 1) / 2.0
    sums = tuple(
        np.concatenate(([0.0], np.cumsum(values))) for values in (y, y * y, t * y)
    )
    for b in reversed(_select_breaks(sums, grid, n)):
        if _passes_chow(sums, b, n):
            return b
    return 0


def _ema_last(closes: np.ndarray, span: int) -> float:
    """Last value of the recursive EMA seeded with the first close."""
    return float(pd.Series(closes).ewm(span=span, adjust=False).mean().iloc[-1])


class Strategy(BaseStrategy):
    universe = [
        "ZN=F",
        "ZB=F",
        "GC=F",
        "SI=F",
        "HG=F",
        "CL=F",
        "NG=F",
        "ZC=F",
        "ZS=F",
        "6E=F",
        "6J=F",
        "6A=F",
    ]
    rebalance = "D"
    lookback = WINDOW

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        grids: dict[int, _Grid] = {}
        target: dict[str, float] = {}
        for ticker in self.universe:
            values = prices[ticker].iloc[-WINDOW:].to_numpy(dtype=float)
            closes = values[np.isfinite(values) & (values > 0.0)]
            n = len(closes)
            if n < MIN_CLOSES:
                target[ticker] = 0.0
                continue
            if n not in grids:
                grids[n] = _build_grid(n)
            recent = closes[_reset_position(closes, grids[n]) :]
            is_long = _ema_last(recent, FAST_SPAN) > _ema_last(recent, SLOW_SPAN)
            target[ticker] = SLICE if is_long else 0.0
        return target
