"""Liquidity sweep, FVG inversion and trendline break on 15-minute QQQ.

Paper: Syed, A. R. (2026), "Sweep -> IFVG -> Trendline Break: A Refined
Three-Confirmation Intraday Strategy - Definition and Multi-Timeframe
Evaluation on NAS100", Zenodo. doi:10.5281/zenodo.24442588

Rules (meta.json "rules"):
1. Data: 15-minute QQQ bars (open, high, low, close), regular hours 09:30-16:00
   ET. The strategy decides at every 15-minute bar close from 09:45 to 15:45 ET
   and at 'close-1'. Orders fill one minute later.
2. Swing points: a bar is a swing high if its high is strictly greater than the
   highs of the 2 bars before and the 2 bars after it. A swing low is defined
   the same way with lows. A swing point is known only once the 2 bars after it
   have closed. Swing points are searched over today's and the previous
   session's bars.
3. Liquidity levels for a long setup: the previous regular session's low, and
   every confirmed swing low from the previous session or earlier today that no
   bar between it and the current bar has already traded below. Liquidity
   levels for a short setup are the mirror: the previous session's high and the
   untouched swing highs.
4. Step 1, the sweep (long case): a bar today whose low is below at least one
   long-side liquidity level and whose close is above that level. Record the
   sweep bar's low as the stop level. A later qualifying sweep replaces an
   earlier pending one.
5. Step 2, the FVG inversion (long case): a bearish fair value gap is a set of
   three consecutive bars where the third bar's high is below the first bar's
   low. The gap lies between the third bar's high and the first bar's low. The
   gap must have formed within the 10 bars before the inversion bar. The
   inversion is the first bar, at or after the sweep bar and within 8 bars of
   it, that closes above the gap top (the first bar's low). It cannot be the
   same bar as the sweep.
6. Step 3, the trendline break (long case): take the two most recent confirmed
   swing highs as of the current bar and draw the straight line through them,
   in bar-index units. The break occurs when a bar at or after the inversion
   bar closes above that line extended to the current bar, and the previous
   bar's close was at or below the line. The sequence must complete within 12
   bars of the sweep, otherwise it is discarded.
7. Short setups mirror the long case (sweep above a high-side level closing back
   below it, inversion of a bullish FVG by a close below the gap bottom, close
   below the line through the two most recent swing lows). Stop = sweep high.
8. Entry window: a trade is opened only when step 3 completes on a bar that
   closes between 09:45 and 11:00 ET inclusive. At most one trade per day. If a
   long and a short setup complete on the same bar, no trade is taken.
9. Position: 100% of NAV, long or short QQQ. Reference entry = close of the
   signal bar; R = distance from that close to the stop; target = entry +/- 2R.
   Skip the trade if R <= 0.
10. Exit: at each later 15-minute decision time, close the position if the
    just-completed bar touched the stop or the target (both in one bar = stop).
    Any open position is closed at 'close-1'. Nothing is held overnight.

Implementation notes
* Stateless: at every decision the whole day is replayed from today's and the
  previous session's bars (bar indices run over both sessions, ignoring the
  overnight gap). The engine's holdings decide whether to act: enter only when
  the signal bar is the bar just completed; exit when the replay says the just
  completed bar hit the stop or target.
* The short side is the long-side logic applied to mirrored prices
  (high' = -low, low' = -high, close' = -close), which reproduces rule 7 exactly.
* A new sweep restarts that side's sequence (the pending inversion is dropped).
  After a sequence completes (traded, skipped, outside the window or clashing
  with the other side) that side's state is reset and the search continues;
  only an actual trade uses up the day's one trade. A setup skipped for R <= 0
  does not count as the day's trade.
* A sweep may be of any level satisfying low < level < close; the previous
  session's extreme has no "untouched" requirement (rules list it unconditionally).
* FVGs may span the overnight gap (bar indices are concatenated); they need not
  form after the sweep. Exits are checked from the bar after the signal bar, on
  bar highs/lows only (close-based decision, fill one minute later).
* 'close-1' is recognised as the decision whose minute is not a multiple of 15.
  If no previous session is in the window, only today's swing points are used.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "QQQ"
SWING_SIDE = 2
FVG_LOOKBACK = 10
INVERSION_MAX = 8
SEQUENCE_MAX = 12
WINDOW_START_MIN = 9 * 60 + 45
WINDOW_END_MIN = 11 * 60
TARGET_R = 2.0


def _swings(x: np.ndarray, sign: float) -> list[int]:
    """Indices of swing highs (sign=+1) or swing lows (sign=-1) of x."""
    y = sign * x
    out = []
    for i in range(SWING_SIDE, len(y) - SWING_SIDE):
        nbrs = np.concatenate((y[i - SWING_SIDE:i], y[i + 1:i + 1 + SWING_SIDE]))
        if bool(np.all(y[i] > nbrs)):
            out.append(i)
    return out


def _inverts(h: np.ndarray, l: np.ndarray, c: np.ndarray, j: int) -> bool:
    """Bar j closes above the top of a bearish FVG formed within 10 bars before j."""
    for third in range(max(2, j - FVG_LOOKBACK), j):
        a = third - 2
        if h[third] < l[a] and c[j] > l[a]:
            return True
    return False


def _breaks(h: np.ndarray, c: np.ndarray, swing_highs: list[int], j: int) -> bool:
    """Bar j closes above the line through the two latest confirmed swing highs."""
    conf = [i for i in swing_highs if i + SWING_SIDE <= j]
    if len(conf) < 2 or j < 1:
        return False
    i1, i2 = conf[-2], conf[-1]
    slope = (h[i2] - h[i1]) / (i2 - i1)
    line_j = h[i2] + slope * (j - i2)
    line_prev = h[i2] + slope * (j - 1 - i2)
    return bool(c[j] > line_j and c[j - 1] <= line_prev)


def _completions(h: np.ndarray, l: np.ndarray, c: np.ndarray, p0: int) -> dict[int, float]:
    """Long-side sequences completed on today's bars: {break bar index: stop}."""
    n = len(c)
    swing_lows = _swings(l, -1.0)
    swing_highs = _swings(h, 1.0)
    prev_low = float(l[:p0].min()) if p0 > 0 else math.nan
    out: dict[int, float] = {}
    sweep, inv, stop = -1, -1, math.nan
    for j in range(p0, n):
        levels = [prev_low] if p0 > 0 else []
        for i in swing_lows:
            if i + SWING_SIDE < j and float(l[i + 1:j].min()) >= l[i]:
                levels.append(float(l[i]))
        if any(l[j] < v < c[j] for v in levels):
            sweep, inv, stop = j, -1, float(l[j])
            continue
        if sweep < 0:
            continue
        if j - sweep > SEQUENCE_MAX:
            sweep, inv = -1, -1
            continue
        if inv < 0 and j - sweep <= INVERSION_MAX and _inverts(h, l, c, j):
            inv = j
        if inv >= 0 and _breaks(h, c, swing_highs, j):
            out[j] = stop
            sweep, inv = -1, -1
    return out


class Strategy(BaseStrategy):
    universe = ["QQQ"]
    rebalance = "I"
    decision_times = [f"{m // 60:02d}:{m % 60:02d}" for m in range(585, 946, 15)] + ["close-1"]
    bar = "15Min"
    fields = ["open", "high", "low", "close"]
    lookback = 80

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        held = float(ctx.holdings.get(TICKER, 0.0)) != 0.0
        if ctx.time is not None and ctx.time.minute % 15 != 0:  # close-1
            return {TICKER: 0.0} if held else None

        df = pd.DataFrame({
            "high": prices["high"][TICKER],
            "low": prices["low"][TICKER],
            "close": prices["close"][TICKER],
        }).dropna()
        if df.empty:
            return {TICKER: 0.0} if held else None

        day = df.index.normalize()
        today = day[-1]
        is_today = day == today
        earlier = day[~is_today]
        keep = is_today | (day == earlier.max()) if len(earlier) else is_today
        df = df[keep]
        p0 = int((~(df.index.normalize() == today)).sum())

        h = df["high"].to_numpy(dtype=float)
        l = df["low"].to_numpy(dtype=float)
        c = df["close"].to_numpy(dtype=float)
        minutes = df.index.hour * 60 + df.index.minute
        longs = _completions(h, l, c, p0)
        shorts = _completions(-l, -h, -c, p0)

        n = len(c)
        signal, direction, stop = -1, 0.0, math.nan
        for j in range(p0, n):
            if not WINDOW_START_MIN <= minutes[j] <= WINDOW_END_MIN:
                continue
            in_long, in_short = j in longs, j in shorts
            if in_long == in_short:
                continue
            d = 1.0 if in_long else -1.0
            s = longs[j] if in_long else -shorts[j]
            if d * (c[j] - s) > 0.0:
                signal, direction, stop = j, d, s
                break

        exit_bar = -1
        if signal >= 0:
            target = c[signal] + direction * TARGET_R * (c[signal] - stop) * direction
            for k in range(signal + 1, n):
                if direction > 0:
                    hit = l[k] <= stop or h[k] >= target
                else:
                    hit = h[k] >= stop or l[k] <= target
                if hit:
                    exit_bar = k
                    break

        last = n - 1
        if held:
            if signal < 0 or exit_bar == last:
                return {TICKER: 0.0}
            return None
        if signal == last:
            return {TICKER: direction}
        return None
