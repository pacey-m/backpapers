"""Algorithmic chart patterns on individual stocks.

Paper: Lo, A. W., Mamaysky, H. and Wang, J. (2000), "Foundations of Technical
Analysis: Computational Algorithms, Statistical Inference, and Empirical
Implementation", Journal of Finance 55(4), 1705-1765. doi:10.3386/w7613

Rules (meta.json "rules"):
1. Run every session on the adjusted daily closes of the current S&P 500
   members. For each stock take the last 38 closes (days numbered 1 to 38, day
   38 = today). Skip a stock if any of the 38 closes is missing.
2. Smooth the 38 closes with a Nadaraya-Watson kernel regression of price on the
   day number, with Gaussian kernel weights exp(-(i-j)^2 / (2 h^2)).
3. Bandwidth, chosen separately for each stock and window: compute the
   leave-one-out cross-validation squared error (each day predicted from the
   other 37) for every h_cv on the grid 0.5, 0.75, 1.0, ..., 10.0; take the h_cv
   with the smallest total error; then smooth with h = 0.3 x h_cv, using all 38
   days.
4. Find the local extrema of the smoothed series at days 2 to 37: a maximum
   where its slope (first difference) turns from positive to negative, a minimum
   where it turns from negative to positive. A zero difference keeps the
   previous sign.
5. For each smoothed extremum at day s, the pattern point is the highest raw
   close (for a maximum) or lowest raw close (for a minimum) among days s-1, s,
   s+1. Its value is that close and its day is the day on which that close
   occurs.
6. Five-point patterns use five consecutive extrema E1 to E5 whose last one, E5,
   is the smoothed extremum at day 35 exactly.
7. Head-and-shoulders (bearish): E1 is a maximum, E3 > E1 and E3 > E5, E1 and E5
   are each within 1.5% of their average, and E2 and E4 are each within 1.5% of
   their average. Inverse head-and-shoulders (bullish): E1 is a minimum, E3 < E1
   and E3 < E5, with the same two 1.5% conditions.
8. Broadening top (bearish): E1 is a maximum, E1 < E3 < E5 and E2 > E4.
   Broadening bottom (bullish): E1 is a minimum, E1 > E3 > E5 and E2 < E4.
9. Triangle top (bearish): E1 is a maximum, E1 > E3 > E5 and E2 < E4. Triangle
   bottom (bullish): E1 is a minimum, E1 < E3 < E5 and E2 > E4.
10. Rectangle top (bearish): E1 is a maximum; E1, E3, E5 are each within 0.75%
    of their average; E2 and E4 are each within 0.75% of their average; the
    lowest of E1, E3, E5 is above the highest of E2, E4. Rectangle bottom
    (bullish): E1 is a minimum, the same 0.75% conditions, and the lowest top
    (E2, E4) is above the highest bottom (E1, E3, E5).
11. Double top (bearish): a maximum E1, and Ea = the highest of all later maxima
    in the window, where Ea comes from the smoothed maximum at day 35, E1 and Ea
    are each within 1.5% of their average, and their days are more than 22
    apart. Double bottom (bullish): the mirror image with minima, Ea being the
    lowest later minimum.
12. A stock is a long signal if it completes at least one bullish pattern and no
    bearish one today, and a short signal if it completes at least one bearish
    pattern and no bullish one. A stock with both is ignored.
13. Long side: split +50% of NAV equally among the long signals, at most 5% per
    stock. Short side: split -50% of NAV equally among the short signals, at
    most 5% per stock. Any amount left over stays uninvested.
14. The target weights are recomputed from scratch every session. Trades execute
    at the next session's close.

Implementation notes
* Every pattern ends at the one smoothed extremum at day 35. A maximum there can
  only complete bearish patterns and a minimum only bullish ones, so no stock
  can have both signals (rule 12).
* Cross-validation ties go to the smallest h_cv. Kernel log-weights are taken
  relative to the largest in each row to avoid division by zero.
* Smoothed differences within 1e-12 of the price level are floating-point noise
  and count as zero.
* Raw pattern-point ties go to day s first, then the earlier day.
* "Within x% of their average" means |Ei - mean| / mean <= x.
* Double patterns: E1 is any earlier maximum (minimum) for which no later
  maximum (minimum) in the window, including any after day 35, is higher (lower)
  than the day-35 one. The day separation uses the raw pattern-point days.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 38
CV_GRID = [0.25 * k for k in range(2, 41)]  # 0.5, 0.75, ..., 10.0
BANDWIDTH_FACTOR = 0.3
CONFIRM_INDEX = 34          # day 35, counting from 0
ZERO_TOL = 1e-12
SHOULDER_TOL = 0.015
RECTANGLE_TOL = 0.0075
DOUBLE_TOL = 0.015
DOUBLE_MIN_GAP = 22         # days must be MORE than this apart
SIDE_GROSS = 0.50
MAX_NAME_WEIGHT = 0.05

# A pattern point: (smoothed day index, is maximum, raw close, raw close's day index)
Point = tuple[int, bool, float, int]


def _smoother(h: float, leave_one_out: bool) -> np.ndarray:
    """Nadaraya-Watson weight matrix for bandwidth h (rows sum to 1)."""
    days = np.arange(WINDOW, dtype=float)
    log_w = -((days[:, None] - days[None, :]) ** 2) / (2.0 * h * h)
    if leave_one_out:
        np.fill_diagonal(log_w, -np.inf)
    w = np.exp(log_w - log_w.max(axis=1, keepdims=True))
    return w / w.sum(axis=1, keepdims=True)


LOO_MATRICES = [_smoother(h, True) for h in CV_GRID]
FULL_MATRICES = [_smoother(BANDWIDTH_FACTOR * h, False) for h in CV_GRID]


def _smooth(closes: np.ndarray) -> np.ndarray:
    """Smooth each column (stock) with its own cross-validated bandwidth."""
    errors = np.stack([((closes - m @ closes) ** 2).sum(axis=0) for m in LOO_MATRICES])
    best = errors.argmin(axis=0)
    smoothed = np.empty_like(closes)
    for k in np.unique(best):
        cols = best == k
        smoothed[:, cols] = FULL_MATRICES[int(k)] @ closes[:, cols]
    return smoothed


def _slope_signs(smoothed: np.ndarray) -> np.ndarray:
    """Sign of each first difference; a zero keeps the previous sign."""
    diff = np.diff(smoothed, axis=0)
    noise = np.abs(diff) <= ZERO_TOL * np.abs(smoothed[:-1])
    signs = np.where(noise, 0.0, np.sign(diff))
    for k in range(1, len(signs)):
        signs[k] = np.where(signs[k] == 0.0, signs[k - 1], signs[k])
    return signs


def _pattern_point(raw: list[float], s: int, is_max: bool) -> Point:
    pick = max if is_max else min
    # max/min keep the first of equal values: day s, then the earlier day.
    day = pick((s, s - 1, s + 1), key=lambda d: raw[d])
    return s, is_max, raw[day], day


def _within(values: tuple[float, ...], tol: float) -> bool:
    mean = sum(values) / len(values)
    return all(abs(v - mean) / mean <= tol for v in values)


def _five_point(e: list[float], first_is_max: bool) -> bool:
    """Bearish patterns if E1 is a maximum, bullish ones if it is a minimum."""
    e1, e2, e3, e4, e5 = e
    shoulders = _within((e1, e5), SHOULDER_TOL) and _within((e2, e4), SHOULDER_TOL)
    flat = _within((e1, e3, e5), RECTANGLE_TOL) and _within((e2, e4), RECTANGLE_TOL)
    if first_is_max:
        head_and_shoulders = e3 > e1 and e3 > e5 and shoulders
        broadening = e1 < e3 < e5 and e2 > e4
        triangle = e1 > e3 > e5 and e2 < e4
        rectangle = flat and min(e1, e3, e5) > max(e2, e4)
    else:
        head_and_shoulders = e3 < e1 and e3 < e5 and shoulders
        broadening = e1 > e3 > e5 and e2 < e4
        triangle = e1 < e3 < e5 and e2 > e4
        rectangle = flat and min(e2, e4) > max(e1, e3, e5)
    return head_and_shoulders or broadening or triangle or rectangle


def _double(points: list[Point], last: int) -> bool:
    """Double top (day-35 maximum) or double bottom (day-35 minimum)."""
    _, is_max, ea, day_a = points[last]
    pick = max if is_max else min
    for q in range(last):
        _, kind, e1, day_1 = points[q]
        if kind != is_max:
            continue
        extreme = pick(value for _, k, value, _ in points[q + 1:] if k == is_max)
        if ea == extreme and _within((e1, ea), DOUBLE_TOL) and day_a - day_1 > DOUBLE_MIN_GAP:
            return True
    return False


def _completes_pattern(points: list[Point], last: int) -> bool:
    """Whether the extremum at points[last] (day 35) completes any pattern."""
    if last >= 4:
        five = points[last - 4:last + 1]
        if _five_point([p[2] for p in five], five[0][1]):
            return True
    return _double(points, last)


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "D"
    lookback = WINDOW

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < WINDOW:
            return {}
        window = prices.iloc[-WINDOW:].dropna(axis=1, how="any")
        if window.shape[1] == 0:
            return {}
        closes = window.to_numpy(dtype=float)
        signs = _slope_signs(_smooth(closes))
        # Row r of turns marks an extremum at day index r + 1.
        turns = signs[:-1] * signs[1:] < 0.0

        longs: list[str] = []
        shorts: list[str] = []
        for j in np.flatnonzero(turns[CONFIRM_INDEX - 1]):
            raw = closes[:, j].tolist()
            days = (np.flatnonzero(turns[:, j]) + 1).tolist()
            points = [_pattern_point(raw, s, bool(signs[s - 1, j] > 0.0)) for s in days]
            last = days.index(CONFIRM_INDEX)
            if not _completes_pattern(points, last):
                continue
            ticker = window.columns[j]
            if points[last][1]:
                shorts.append(ticker)
            else:
                longs.append(ticker)

        target: dict[str, float] = {}
        if longs:
            size = min(SIDE_GROSS / len(longs), MAX_NAME_WEIGHT)
            target.update({t: size for t in longs})
        if shorts:
            size = min(SIDE_GROSS / len(shorts), MAX_NAME_WEIGHT)
            target.update({t: -size for t in shorts})
        return target
