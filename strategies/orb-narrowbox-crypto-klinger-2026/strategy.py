"""Narrow-box opening-range breakout on crypto (New York open).

Paper: Klinger, W. (2026), "Opening-Range Breakouts Across 29 Markets:
Out-of-Sample Evidence and the Same-Bar Ambiguity Bias in Intraday Backtests".
doi:10.5281/zenodo.25252521

Rules (meta.json "rules"):
1. Run separately for BTC-USD, ETH-USD and LTC-USD on every calendar day,
   weekends included (our choice). The box is the highest high and lowest low
   from 09:00 to 09:30 New York time, adjusted for US daylight saving
   (13:00-13:30 or 14:00-14:30 UTC).
2. Compute the daily ATR(14) as the simple average of the true range over the 14
   completed UTC days before today (simple average and UTC days are our choice).
3. Trade a coin only if its box is narrow: box width divided by the box midpoint
   is below the median of that same ratio over the previous 20 days (definition
   and 20-day window are our choice).
4. On a narrow-box day, act as if a buy stop rested at the box high and a sell
   stop at the box low. Check every 5 minutes from 09:35 New York time. The
   first edge touched sets the direction (long for the high, short for the low),
   and the order is sent at that check. If one 1-minute bar is the first to touch
   both edges, do not trade that coin that day (our choice). Take at most one
   trade per coin per day (our choice). Cancel untriggered orders at 16:00 New
   York time (our choice).
5. Set the stop 0.25 times the daily ATR from the triggered box edge, against the
   trade. Set the target four times that distance from the same edge, in the
   trade's favour. At each 5-minute check after entry, close the position if the
   high or low since the triggering bar has touched the stop or the target.
6. Close any open position at 16:00 New York time (session-close time exit; our
   choice among the paper's exits).
7. Size each trade so that hitting the stop loses about 0.25% of NAV: absolute
   weight = 0.0025 divided by (0.25 x ATR / box edge price), capped at 0.66 per
   coin. Keep the weight unchanged until exit. All other capital stays in cash
   (sizing is our choice).

Implementation notes
* Bars are 1-minute bars indexed by their END time (UTC). A bar belongs to the
  box if it ends in (09:00, 09:30] New York time, and can trigger an entry only
  if it starts at or after 09:30. A UTC day holds the bars ending in
  (00:00, 24:00].
* Decision times run every 5 minutes from 13:35 to 21:00 UTC, which covers both
  daylight-saving regimes. US DST runs from the second Sunday of March to the
  first Sunday of November.
* No state is kept. An entry is sent only when the day's first touching bar
  ended after the previous check, which gives at most one trade per coin a day.
* A touch is high >= box high or low <= box low. The stop also counts if touched
  within the triggering bar; the target counts only from the following bar.
* A box needs at least 24 of its 30 minutes. A coin is skipped unless all of the
  previous 20 days have such a box and all 15 days needed for the ATR (14 true
  ranges and the close before the first) have data.
* No entries at the 16:00 check. A position still held outside 09:35-16:00 New
  York time (normally none) is closed.
* The engine limits gross exposure to 2. Three positions at 0.66 fit within it,
  but if held positions have drifted, a new entry is trimmed to the room left.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

COINS = ["BTC-USD", "ETH-USD", "LTC-USD"]

BOX_START_HOUR_NY = 9
BOX_LENGTH = pd.Timedelta(minutes=30)
CLOSE_HOUR_NY = 16
CHECK_MINUTES = 5
CHECK = pd.Timedelta(minutes=CHECK_MINUTES)
ONE_DAY = pd.Timedelta(days=1)
MIN_BOX_MINUTES = 24
MEDIAN_DAYS = 20
ATR_DAYS = 14
STOP_ATR = 0.25
TARGET_MULTIPLE = 4.0
RISK_PER_TRADE = 0.0025
MAX_WEIGHT = 0.66
MAX_GROSS = 2.0

FIRST_CHECK_UTC = 13 * 60 + 35  # minutes after 00:00 UTC
LAST_CHECK_UTC = 21 * 60


def _ny_offset_hours(day: pd.Timestamp) -> int:
    """Hours New York is behind UTC during the US daytime of ``day``."""
    march = pd.Timestamp(year=day.year, month=3, day=1)
    november = pd.Timestamp(year=day.year, month=11, day=1)
    dst_start = 8 + (6 - march.day_of_week) % 7
    dst_end = 1 + (6 - november.day_of_week) % 7
    is_dst = (3, dst_start) <= (day.month, day.day) < (11, dst_end)
    return 4 if is_dst else 5


def _box(
    index: pd.DatetimeIndex, high: np.ndarray, low: np.ndarray, day: pd.Timestamp
) -> tuple[float, float] | None:
    """(box high, box low) of ``day``, or None if too many minutes are missing."""
    start = day + pd.Timedelta(hours=BOX_START_HOUR_NY + _ny_offset_hours(day))
    i = index.searchsorted(start, side="right")
    j = index.searchsorted(start + BOX_LENGTH, side="right")
    box_high, box_low = high[i:j], low[i:j]
    valid = np.isfinite(box_high) & np.isfinite(box_low)
    if valid.sum() < MIN_BOX_MINUTES:
        return None
    return float(box_high[valid].max()), float(box_low[valid].min())


def _width_ratio(box: tuple[float, float]) -> float:
    box_high, box_low = box
    return (box_high - box_low) / ((box_high + box_low) / 2.0)


def _is_narrow(
    index: pd.DatetimeIndex,
    high: np.ndarray,
    low: np.ndarray,
    today: pd.Timestamp,
    today_box: tuple[float, float],
) -> bool:
    previous = []
    for back in range(1, MEDIAN_DAYS + 1):
        box = _box(index, high, low, today - back * ONE_DAY)
        if box is None:
            return False
        previous.append(_width_ratio(box))
    return _width_ratio(today_box) < float(np.median(previous))


def _atr(
    index: pd.DatetimeIndex,
    high: np.ndarray,
    low: np.ndarray,
    close: np.ndarray,
    today: pd.Timestamp,
) -> float | None:
    """Simple average true range of the ATR_DAYS completed UTC days before today."""
    previous_close = None
    ranges = []
    for back in range(ATR_DAYS + 1, 0, -1):
        day = today - back * ONE_DAY
        i = index.searchsorted(day, side="right")
        j = index.searchsorted(day + ONE_DAY, side="right")
        day_high, day_low, day_close = high[i:j], low[i:j], close[i:j]
        valid = np.isfinite(day_high) & np.isfinite(day_low) & np.isfinite(day_close)
        if not valid.any():
            return None
        if previous_close is not None:
            top = float(day_high[valid].max())
            bottom = float(day_low[valid].min())
            ranges.append(max(top - bottom, abs(top - previous_close), abs(bottom - previous_close)))
        previous_close = float(day_close[valid][-1])
    return float(np.mean(ranges))


def _orders(changes: dict[str, float]) -> dict[str, float | None] | None:
    """Trade only the coins in ``changes``; keep all others as they are."""
    if not changes:
        return None
    return {coin: changes.get(coin) for coin in COINS}


class Strategy(BaseStrategy):
    universe = ["BTC-USD", "ETH-USD", "LTC-USD"]
    rebalance = "I"
    bar = "1Min"
    fields = ["high", "low", "close"]
    lookback = 22 * 1440  # 20 previous boxes and 15 previous UTC days
    decision_times = [
        f"{minute // 60:02d}:{minute % 60:02d}"
        for minute in range(FIRST_CHECK_UTC, LAST_CHECK_UTC + 1, 5)
    ]

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        now = ctx.time
        if now is None:
            return None

        today = now.normalize()
        offset = _ny_offset_hours(today)
        box_end = today + pd.Timedelta(hours=BOX_START_HOUR_NY + offset) + BOX_LENGTH
        close_time = today + pd.Timedelta(hours=CLOSE_HOUR_NY + offset)
        held = {coin: w for coin, w in ctx.holdings.items() if w != 0.0}

        if now < box_end + CHECK or now >= close_time:
            return _orders({coin: 0.0 for coin in held})

        index = prices.index
        first = index.searchsorted(box_end, side="right")
        last = index.searchsorted(now, side="right")

        exits: dict[str, float] = {}
        entries: dict[str, float] = {}
        for coin in self.universe:
            high = prices[("high", coin)].to_numpy(dtype=float)
            low = prices[("low", coin)].to_numpy(dtype=float)

            box = _box(index, high, low, today)
            if box is None:
                continue
            box_high, box_low = box

            session_high = high[first:last]
            session_low = low[first:last]
            up = session_high >= box_high
            down = session_low <= box_low
            touched = np.flatnonzero(up | down)
            if touched.size == 0:
                continue
            trigger = int(touched[0])
            if up[trigger] and down[trigger]:
                continue

            position = held.get(coin, 0.0)
            if position != 0.0:
                direction = 1.0 if position > 0.0 else -1.0
            else:
                if index[first + trigger] <= now - CHECK:
                    continue  # triggered before an earlier check: no second trade
                if not _is_narrow(index, high, low, today, box):
                    continue
                direction = 1.0 if up[trigger] else -1.0

            close = prices[("close", coin)].to_numpy(dtype=float)
            atr = _atr(index, high, low, close, today)
            if atr is None or not atr > 0.0:
                continue
            edge = box_high if direction > 0.0 else box_low
            risk = STOP_ATR * atr

            if position == 0.0:
                entries[coin] = direction * min(RISK_PER_TRADE / (risk / edge), MAX_WEIGHT)
                continue

            stop = edge - direction * risk
            target = edge + direction * TARGET_MULTIPLE * risk
            if direction > 0.0:
                stopped = bool((session_low[trigger:] <= stop).any())
                reached = bool((session_high[trigger + 1:] >= target).any())
            else:
                stopped = bool((session_high[trigger:] >= stop).any())
                reached = bool((session_low[trigger + 1:] <= target).any())
            if stopped or reached:
                exits[coin] = 0.0

        changes = dict(exits)
        gross = sum(abs(w) for coin, w in held.items() if coin not in exits)
        for coin, weight in entries.items():
            size = min(abs(weight), MAX_GROSS - gross)
            if size > 0.0:
                changes[coin] = float(size if weight > 0.0 else -size)
                gross += size
        return _orders(changes)
