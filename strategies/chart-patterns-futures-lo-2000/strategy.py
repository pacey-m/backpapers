"""Kernel-smoothed chart patterns on futures.

Paper: Lo, A. W., Mamaysky, H. and Wang, J. (2000), "Foundations of Technical
Analysis: Computational Algorithms, Statistical Inference, and Empirical
Implementation", Journal of Finance 55(4), 1705-1765. doi:10.3386/w7613

Rules (meta.json "rules"):
1. Run every session, separately for each of the 16 futures. Take the latest 38
   daily closes up to the decision date and rebuild a price index from their
   daily returns: the first value is 100 and each later value is the previous one
   times (close / previous close). Index the days 0 to 37. All pattern tests use
   this index, never the back-adjusted price level. If fewer than 38 closes are
   available, or any is missing, there is no signal for that day.
2. Smooth the index with a Nadaraya-Watson regression on the day number using a
   Gaussian kernel: m(s) = sum over u of K((s-u)/h) * P(u) divided by sum over u
   of K((s-u)/h), with K(z) = exp(-z*z/2) and u running over all 38 days.
3. Choose the bandwidth anew for each window. For each h_cv in the grid 0.50,
   0.75, 1.00, ..., 10.00 sessions, compute the leave-one-out mean squared error
   (each day predicted from the other 37). Take the h_cv with the smallest error
   and smooth with h = 0.3 * h_cv.
4. A smoothed local maximum is a day s from 1 to 36 with m(s) > m(s-1) and
   m(s) > m(s+1); a local minimum has both inequalities reversed. For each one,
   the extremum value is the highest (maximum) or lowest (minimum) unsmoothed
   index value on days s-1, s, s+1. The extrema are ordered by their smoothed
   day s.
5. A window can give a signal only if there is a smoothed extremum on day 34, so
   that the pattern has just completed and three further sessions have confirmed
   it. Extrema on days 35 and 36 are ignored.
6. Five-extremum patterns use E1..E5, the five consecutive extrema that end with
   the one on day 34 (E5). Head-and-shoulders (bearish): E1 is a maximum,
   E3 > E1, E3 > E5, E1 and E5 are each within 1.5% of their average, and E2 and
   E4 are each within 1.5% of their average. Inverse head-and-shoulders
   (bullish): E1 is a minimum, E3 < E1, E3 < E5, with the same two 1.5%
   conditions.
7. Broadening top (bearish): E1 is a maximum, E1 < E3 < E5 and E2 > E4.
   Broadening bottom (bullish): E1 is a minimum, E1 > E3 > E5 and E2 < E4.
8. Triangle top (bearish): E1 is a maximum, E1 > E3 > E5 and E2 < E4. Triangle
   bottom (bullish): E1 is a minimum, E1 < E3 < E5 and E2 > E4.
9. Rectangle top (bearish): E1 is a maximum; E1, E3, E5 are each within 0.75% of
   their average; E2 and E4 are each within 0.75% of their average; and the
   lowest of E1, E3, E5 is above the highest of E2, E4. Rectangle bottom
   (bullish): E1 is a minimum; the same 0.75% conditions; and the lowest of
   E2, E4 is above the highest of E1, E3, E5.
10. Double top (bearish): let A be the first smoothed maximum in the window and
    B the highest-valued maximum among those after A and up to day 34. B must be
    the extremum on day 34, A and B must each be within 1.5% of their average,
    and B's day minus A's day must be more than 22 sessions. Double bottom
    (bullish): the mirror image, with the first minimum and the lowest later
    minimum.
11. A day's signal for a market is +1 if at least one bullish pattern and no
    bearish pattern is detected, -1 if at least one bearish and no bullish
    pattern is detected, and 0 otherwise.
12. Each market's position follows its most recent non-zero signal among the
    last 5 sessions (the decision date and the four before it): long for +1,
    short for -1, flat if there is none. A newer signal replaces an older one and
    restarts the 5-session holding period.
13. The size of a position is 0.05 divided by the market's annualised volatility
    (standard deviation of the last 60 daily returns up to the signal date, times
    the square root of 252), capped at 0.5 of NAV in notional. It stays fixed
    while the same signal is held.
14. If the absolute weights add up to more than 2, scale all of them down
    proportionally so that they add up to 2. Capital that is not used stays in
    cash. If the target weights are identical to the previous session's targets,
    make no trade.

Implementation notes
* Stateless: each call recomputes the signals of the last 6 sessions, which give
  the targets of the decision date and of the previous session.
* The price index is computed as 100 * close / first close, which equals the
  chained product in rule 1.
* A window with a missing, non-finite or non-positive close gives no signal. If
  the 61 closes needed for volatility contain such a value, or volatility is
  zero, the signal cannot be sized and the market is flat.
* Volatility is the sample standard deviation (ddof = 1).
* A tie in cross-validation error takes the smaller bandwidth. In a double top
  (bottom), a later maximum (minimum) with the same value as the one on day 34
  does not disqualify it.
* When any target differs from the previous session's, the whole target
  portfolio is sent, so all markets are brought back to their targets.
* The gross limit is applied with a negligible margin against float rounding.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 38
BASE_VALUE = 100.0
GRID = 0.50 + 0.25 * np.arange(39)  # 0.50, 0.75, ..., 10.00
BANDWIDTH_FACTOR = 0.3
PATTERN_DAY = 34
HS_TOL = 0.015
RECT_TOL = 0.0075
DOUBLE_TOL = 0.015
DOUBLE_MIN_GAP = 22
HOLD_SESSIONS = 5
VOL_WINDOW = 60
ANNUALISATION = 252
TARGET_VOL = 0.05
MAX_POSITION = 0.5
MAX_GROSS = 2.0
ROUNDING_MARGIN = 1e-12


def _kernel_weights(h: float, leave_one_out: bool) -> np.ndarray:
    """Normalised Gaussian kernel weights on the day numbers 0..WINDOW-1."""
    days = np.arange(WINDOW, dtype=float)
    kernel = np.exp(-0.5 * ((days[:, None] - days[None, :]) / h) ** 2)
    if leave_one_out:
        np.fill_diagonal(kernel, 0.0)
    return kernel / kernel.sum(axis=1, keepdims=True)


# The day numbers never change, so the weight matrices are fixed.
LOO_WEIGHTS = np.stack([_kernel_weights(float(h), True) for h in GRID])
SMOOTH_WEIGHTS = np.stack(
    [_kernel_weights(BANDWIDTH_FACTOR * float(h), False) for h in GRID]
)


def _usable(closes: np.ndarray) -> bool:
    return bool(np.all(np.isfinite(closes)) and np.all(closes > 0.0))


def _within(values: list[float], tolerance: float) -> bool:
    mean = sum(values) / len(values)
    return all(abs(v - mean) <= tolerance * mean for v in values)


def _extrema(index: np.ndarray) -> list[tuple[int, bool, float]]:
    """(day, is_maximum, value) of the smoothed extrema up to PATTERN_DAY."""
    errors = ((LOO_WEIGHTS @ index - index) ** 2).mean(axis=1)
    smooth = SMOOTH_WEIGHTS[int(np.argmin(errors))] @ index
    found: list[tuple[int, bool, float]] = []
    for s in range(1, PATTERN_DAY + 1):
        if smooth[s] > smooth[s - 1] and smooth[s] > smooth[s + 1]:
            found.append((s, True, float(index[s - 1:s + 2].max())))
        elif smooth[s] < smooth[s - 1] and smooth[s] < smooth[s + 1]:
            found.append((s, False, float(index[s - 1:s + 2].min())))
    return found


def _signal(closes: np.ndarray) -> int:
    """+1, -1 or 0 for one window of WINDOW closes."""
    if len(closes) != WINDOW or not _usable(closes):
        return 0
    extrema = _extrema(BASE_VALUE * closes / closes[0])
    if not extrema or extrema[-1][0] != PATTERN_DAY:
        return 0

    bullish = False
    bearish = False

    if len(extrema) >= 5:
        first_is_max = extrema[-5][1]
        e1, e2, e3, e4, e5 = (value for _, _, value in extrema[-5:])
        shoulders = _within([e1, e5], HS_TOL) and _within([e2, e4], HS_TOL)
        flat = _within([e1, e3, e5], RECT_TOL) and _within([e2, e4], RECT_TOL)
        if first_is_max:
            head_and_shoulders = e3 > e1 and e3 > e5 and shoulders
            broadening = e1 < e3 < e5 and e2 > e4
            triangle = e1 > e3 > e5 and e2 < e4
            rectangle = flat and min(e1, e3, e5) > max(e2, e4)
            if head_and_shoulders or broadening or triangle or rectangle:
                bearish = True
        else:
            head_and_shoulders = e3 < e1 and e3 < e5 and shoulders
            broadening = e1 > e3 > e5 and e2 < e4
            triangle = e1 < e3 < e5 and e2 > e4
            rectangle = flat and min(e2, e4) > max(e1, e3, e5)
            if head_and_shoulders or broadening or triangle or rectangle:
                bullish = True

    # Double top / bottom: the extremum on day 34 is B.
    b_day, b_is_max, b_value = extrema[-1]
    same_kind = [(day, value) for day, is_max, value in extrema if is_max == b_is_max]
    if len(same_kind) >= 2:
        a_day, a_value = same_kind[0]
        later = [value for _, value in same_kind[1:]]
        best = max(later) if b_is_max else min(later)
        if (
            b_value == best
            and _within([a_value, b_value], DOUBLE_TOL)
            and b_day - a_day > DOUBLE_MIN_GAP
        ):
            if b_is_max:
                bearish = True
            else:
                bullish = True

    if bullish and not bearish:
        return 1
    if bearish and not bullish:
        return -1
    return 0


def _size(closes: np.ndarray) -> float:
    """Volatility-scaled notional, using closes up to the signal date."""
    if len(closes) < VOL_WINDOW + 1:
        return 0.0
    window = closes[-(VOL_WINDOW + 1):]
    if not _usable(window):
        return 0.0
    returns = window[1:] / window[:-1] - 1.0
    vol = float(np.std(returns, ddof=1)) * math.sqrt(ANNUALISATION)
    if not vol > 0.0:
        return 0.0
    return min(TARGET_VOL / vol, MAX_POSITION)


def _position(closes: np.ndarray, signals: list[int], offset: int) -> float:
    """Target of the session ``offset`` rows before the last one."""
    for lag in range(offset, offset + HOLD_SESSIONS):
        if signals[lag] != 0:
            return signals[lag] * _size(closes[:len(closes) - lag])
    return 0.0


def _limit_gross(targets: dict[str, float]) -> dict[str, float]:
    gross = sum(abs(w) for w in targets.values())
    if gross <= MAX_GROSS:
        return targets
    scale = MAX_GROSS / gross * (1.0 - ROUNDING_MARGIN)
    return {t: w * scale for t, w in targets.items()}


class Strategy(BaseStrategy):
    universe = [
        "ES=F", "NQ=F", "ZN=F", "ZB=F", "CL=F", "NG=F", "GC=F", "HG=F",
        "ZC=F", "ZS=F", "ZW=F", "LE=F", "6E=F", "6J=F", "6B=F", "6A=F",
    ]
    rebalance = "D"
    # 61 closes for the volatility of the oldest signal date (5 sessions back).
    lookback = VOL_WINDOW + 1 + HOLD_SESSIONS

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        current: dict[str, float] = {}
        previous: dict[str, float] = {}
        for ticker in self.universe:
            closes = prices[ticker].to_numpy(dtype=float)
            n = len(closes)
            # signals[lag] is the signal of the session ``lag`` rows back.
            signals = [
                _signal(closes[n - lag - WINDOW:n - lag]) if n - lag >= WINDOW else 0
                for lag in range(HOLD_SESSIONS + 1)
            ]
            current[ticker] = float(_position(closes, signals, 0))
            previous[ticker] = float(_position(closes, signals, 1))

        current = _limit_gross(current)
        if current == _limit_gross(previous):
            return None
        return current
