"""Narrow-box opening-range breakout on the Nasdaq 100 (QQQ).

Paper: Klinger, W. (2026), "Opening-Range Breakouts Across 29 Markets:
Out-of-Sample Evidence and the Same-Bar Ambiguity Bias in Intraday Backtests",
Zenodo. doi:10.5281/zenodo.25252521

Rules (meta.json "rules"):
1. Trade QQQ only, long or short, with 1-minute regular-session bars and times in
   US Eastern. Make at most one trade per day (our choice), never hold overnight,
   and stay in cash on days without a trade.
2. The box is the highest high and lowest low from 09:30 to 10:00, the first 30
   minutes after the open. The paper's selected rule uses 09:00 to 09:30, before
   the open, which our data does not include.
3. The daily ATR(14) is the simple average (our choice) of the true range over
   the 14 completed regular sessions before today. True range is the largest of
   high minus low, |high minus previous close| and |low minus previous close|.
4. Narrow-box filter: trade today only if the box width divided by the box
   midpoint is below the median of the same measure over the previous 20 sessions
   (our choice of definition).
5. Stop-order entry: at every minute from 10:01 to 15:30 (cut-off is our choice),
   look for the first 1-minute bar after 10:00 that reaches the box. A high at or
   above the box high means go long with weight +1.0; a low at or below the box
   low means go short with weight -1.0 (size is our choice). If that first bar
   touches both edges, take the side whose edge is nearer to the bar's open (our
   choice).
6. Set levels from the box edge that triggered, E, with risk R = 0.25 times the
   daily ATR(14). A long has its stop at E minus R and its target at E plus 4R; a
   short has its stop at E plus R and its target at E minus 4R.
7. Check each new 1-minute bar and close the position (weight 0) once the stop or
   the target is touched, taking the stop first if one bar touches both. If the
   entry trigger bar already reaches the stop level, the trade is treated as
   stopped: enter and then exit at the very next decision. No re-entry that day.
8. Any position still open is closed at the session close, using the decision one
   minute before the close. The exit time for the selected rule is our choice
   among the paper's time exits.

Implementation notes
* Bars are indexed by their END time. The box is the bars ending 09:31 to 10:00.
  The trigger search starts with the bar ending 10:01.
* There is one decision per minute, so a trigger is acted on only at the decision
  at its bar's end time. A later decision treats it as already used, which gives
  "no re-entry" without keeping state.
* Stop and target both mean "set the weight to 0", so their order within one bar
  does not change the trade. The target is not checked on the trigger bar.
* Early closes (13:00) are taken from the NYSE's regular calendar: the day after
  Thanksgiving, and 3 July and 24 December when they fall Monday to Thursday.
  On those days the last entry is at 12:30 and positions are closed at 12:59.
* "Minor missing minutes": a session needs at least 25 of its 30 box bars.
  Sessions with fewer have no box and are not counted among the previous 20.
* The first session in the price window may be cut off, so it is not used.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "QQQ"
OPEN_MINUTE = 9 * 60 + 30
BOX_END_MINUTE = 10 * 60
MIN_BOX_BARS = 25
ATR_SESSIONS = 14
FILTER_SESSIONS = 20
RISK_ATR = 0.25
TARGET_R = 4.0
SIZE = 1.0
FULL_CLOSE_MINUTE = 16 * 60
EARLY_CLOSE_MINUTE = 13 * 60
NO_ENTRY_MINUTES = 30
# 23 full sessions of 1-minute bars: the current one, 20 prior boxes and a margin.
LOOKBACK = 23 * 390
# Every minute from 10:01 to 15:58, then one minute before the close.
DECISION_TIMES = [f"{m // 60:02d}:{m % 60:02d}" for m in range(601, 959)] + ["close-1"]


def _close_minute(day: pd.Timestamp) -> int:
    """Closing time of the session, in minutes after midnight."""
    after_thanksgiving = day.month == 11 and day.day_of_week == 4 and 23 <= day.day <= 29
    holiday_eve = (day.month, day.day) in ((7, 3), (12, 24)) and day.day_of_week <= 3
    return EARLY_CLOSE_MINUTE if after_thanksgiving or holiday_eve else FULL_CLOSE_MINUTE


def _minute_of_day(index: pd.DatetimeIndex) -> np.ndarray:
    return np.asarray(index.hour * 60 + index.minute)


def _field(prices: pd.DataFrame, name: str) -> np.ndarray:
    return prices[(name, TICKER)].to_numpy()


def _session_starts(index: pd.DatetimeIndex) -> np.ndarray:
    """First row of each complete session in ``index`` (the first one is dropped)."""
    days = index.normalize()
    return np.flatnonzero(np.asarray(days[1:] != days[:-1])) + 1


def _atr(prices: pd.DataFrame, end: int, starts: np.ndarray) -> float | None:
    """Simple average true range of the 14 sessions before row ``end``."""
    if len(starts) < ATR_SESSIONS + 1:
        return None
    high = np.maximum.reduceat(_field(prices, "high")[:end], starts)
    low = np.minimum.reduceat(_field(prices, "low")[:end], starts)
    close = _field(prices, "close")[np.append(starts[1:], end) - 1]
    h = high[-ATR_SESSIONS:]
    lo = low[-ATR_SESSIONS:]
    previous = close[-ATR_SESSIONS - 1:-1]
    true_range = np.maximum(h - lo, np.maximum(np.abs(h - previous), np.abs(lo - previous)))
    atr = float(true_range.mean())
    return atr if np.isfinite(atr) and atr > 0.0 else None


def _median_box(prices: pd.DataFrame, end: int, starts: np.ndarray) -> float | None:
    """Median box width / midpoint over the previous 20 sessions that have a box."""
    if len(starts) < FILTER_SESSIONS:
        return None
    minutes = _minute_of_day(prices.index[:end])
    in_box = (minutes > OPEN_MINUTE) & (minutes <= BOX_END_MINUTE)
    count = np.add.reduceat(in_box.astype(int), starts)
    high = np.maximum.reduceat(np.where(in_box, _field(prices, "high")[:end], -np.inf), starts)
    low = np.minimum.reduceat(np.where(in_box, _field(prices, "low")[:end], np.inf), starts)
    valid = count >= MIN_BOX_BARS
    high, low = high[valid], low[valid]
    if len(high) < FILTER_SESSIONS:
        return None
    high, low = high[-FILTER_SESSIONS:], low[-FILTER_SESSIONS:]
    return float(np.median((high - low) / ((high + low) / 2.0)))


class Strategy(BaseStrategy):
    universe = ["QQQ"]
    rebalance = "I"
    decision_times = DECISION_TIMES
    bar = "1Min"
    fields = ["open", "high", "low", "close"]
    lookback = LOOKBACK

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        day = ctx.time.normalize()
        minute = ctx.time.hour * 60 + ctx.time.minute
        close_minute = _close_minute(day)
        held = ctx.holdings.get(TICKER, 0.0)

        if held:
            if ctx.entry_date[TICKER].normalize() < day or minute >= close_minute - 1:
                return {TICKER: 0.0}
        elif minute > close_minute - NO_ENTRY_MINUTES:
            return None

        # Current session: the box and the first bar after 10:00 that reaches it.
        start = int(prices.index.searchsorted(day))
        minutes = _minute_of_day(prices.index[start:])
        high = _field(prices, "high")[start:]
        low = _field(prices, "low")[start:]
        in_box = (minutes > OPEN_MINUTE) & (minutes <= BOX_END_MINUTE)
        if in_box.sum() < MIN_BOX_BARS:
            return None
        box_high = float(high[in_box].max())
        box_low = float(low[in_box].min())
        hits = np.flatnonzero((minutes > BOX_END_MINUTE) & ((high >= box_high) | (low <= box_low)))
        if hits.size == 0:
            return None
        first = int(hits[0])
        if not held and minutes[first] != minute:
            return None  # the day's only trigger has already passed

        starts = _session_starts(prices.index[:start])
        atr = _atr(prices, start, starts)
        if atr is None:
            return None

        if held:
            side = 1.0 if held > 0.0 else -1.0
        else:
            median = _median_box(prices, start, starts)
            width = (box_high - box_low) / ((box_high + box_low) / 2.0)
            if median is None or not width < median:
                return None
            up = high[first] >= box_high
            down = low[first] <= box_low
            if up and down:
                bar_open = _field(prices, "open")[start + first]
                side = 1.0 if abs(box_high - bar_open) <= abs(bar_open - box_low) else -1.0
            else:
                side = 1.0 if up else -1.0
            return {TICKER: side * SIZE}

        edge = box_high if side > 0.0 else box_low
        risk = RISK_ATR * atr
        stop = edge - side * risk
        target = edge + side * TARGET_R * risk
        if side > 0.0:
            stopped = bool((low[first:] <= stop).any())
            reached = bool((high[first + 1:] >= target).any())
        else:
            stopped = bool((high[first:] >= stop).any())
            reached = bool((low[first + 1:] <= target).any())
        return {TICKER: 0.0} if stopped or reached else None
