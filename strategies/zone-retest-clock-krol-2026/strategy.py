"""First retest of fresh supply-demand zones in crypto.

Paper: Krol, O. (2026), "Steretic Logic as a Risk Filter for Trend-Following
Trading Systems: Gains over Classical Rules and Limits of the Theory", Zenodo.
doi:10.5281/zenodo.24969583

Rules (meta.json "rules"):
1. Universe: BTC, ETH and LTC against USD, each treated on its own. Zones are
   built from daily UTC bars (open, high, low, close). Entries and exits are
   checked at the end of every hour UTC (01:00 to 23:00 and 24:00) on the
   completed 60-minute bar, and any order decided there fills one minute later.
2. Explosive candle: day t is explosive if its range (high minus low) is at
   least 1.5 times ATR14 and |close - open| is at least 60% of that range. ATR14
   is the simple average of the daily true range over the 14 days ending on
   day t-1.
3. Zone: immediately before the explosive day there must be a base of 1 to 5
   consecutive small candles (high - low no larger than the same ATR14). Count
   backwards from day t-1 and stop at the first candle that is not small or
   after 5 candles. Zone top is the highest high of the base and zone bottom the
   lowest low; H = top - bottom. A rising explosive candle makes a demand zone
   (long); a falling one makes a supply zone (short). The zone is born at the
   close of the explosive day.
4. Zone clock: only the first return counts. It is the first hourly bar after
   the birth day whose low is at or below the top of a demand zone, or whose
   high is at or above the bottom of a supply zone. It can be traded only if
   that bar falls no more than 50 days after the birth day; otherwise the zone
   expires. After its first return a zone is never used again.
5. Entry: the planned entry level L is the near edge (top for demand, bottom for
   supply). The stop S is 0.33 H beyond the far edge. The planned risk is
   R = |L - S| = 1.33 H. The position is opened at the end of the hour of the
   first return, unless that bar has already reached S or its close is already
   at or beyond the profit target.
6. Target: the higher-timeframe trend is up if the last completed week's close
   (weeks end on Sunday) is above the average of the last 20 completed weekly
   closes, and down otherwise, measured when the first return is seen. A trade
   with the trend has its target 4R beyond L; a trade against it uses 2R.
7. Exits and break-even: with E the actual entry price, once an hourly bar after
   entry has a high of at least E + R (long) or a low of at most E - R (short),
   the stop moves to E from the next hour on. At the end of each hour, close the
   position if that hour's low reached the current stop or its high reached the
   target (mirrored for shorts). There is no time exit.
8. Sizing: weight 0.01 * L / |L - S|, positive for long and negative for short.
   At most one position per coin: returns to other zones of that coin while a
   position is open, or in the hour its exit is signalled, are skipped. If
   several zones of a coin have their first return in the same hour, the most
   recently born one that qualifies is used. If the sum of absolute weights
   exceeds 2, all weights are scaled down proportionally. Unused capital is in
   cash, and in hours with no entry or exit nothing changes.

Implementation notes
* Stops and targets are tested on completed hourly bars only.
* The strategy keeps no state. The zone of an open position is rebuilt by
  running the entry test again on the bars up to the signal hour (the entry
  time rounded down to the hour), in the direction of the held position.
* A day belongs to the UTC date on which its hourly bars start, so the bar
  ending at 24:00 is the last bar of the day that is ending.
* When any coin enters or exits, every open position is set back to its
  originally sized weight, then the gross cap is applied.
* A coin whose current hourly bar is missing is skipped: a position in it is
  left untouched, and its current weight counts towards the gross cap.
* lookback = 400 days of hourly bars. This covers the zone age, the 20 weekly
  closes and positions open for about 250 days. A position too old for its zone
  to be rebuilt from this window is closed (a data limit, not a paper rule).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

ATR_DAYS = 14
EXPLOSIVE_RANGE = 1.5
EXPLOSIVE_BODY = 0.6
MAX_BASE = 5
MAX_AGE_DAYS = 50
STOP_BUFFER = 0.33
TREND_WEEKS = 20
REWARD_WITH_TREND = 4.0
REWARD_AGAINST_TREND = 2.0
RISK_PER_TRADE = 0.01
MAX_GROSS = 2.0
ZONE_HISTORY_DAYS = 80   # daily bars needed to find zones up to MAX_AGE_DAYS old
BAR_MINUTES = 60
DAY_MINUTES = 1440
FIELDS = ["open", "high", "low", "close"]


def _minute(stamp: pd.Timestamp) -> int:
    """A timestamp as whole minutes since 1970 (UTC)."""
    return int(stamp.to_datetime64().astype("datetime64[m]").astype(np.int64))


def _trend_up(minute: np.ndarray, day: np.ndarray, close: np.ndarray) -> bool | None:
    """Last completed weekly close above the 20-week average; None if too little history."""
    week = (day + 3) // 7   # Monday to Sunday (1970-01-01 was a Thursday)
    current_week = (minute[-1] // DAY_MINUTES + 3) // 7
    week_ends = np.flatnonzero(np.append(week[1:] != week[:-1], True))
    week_ends = week_ends[week[week_ends] < current_week]
    if len(week_ends) < TREND_WEEKS:
        return None
    closes = close[week_ends[-TREND_WEEKS:]]
    return bool(closes[-1] > closes.mean())


def _find_setup(
    minute: np.ndarray, day: np.ndarray, bars: np.ndarray, only_side: int = 0
) -> tuple[int, float, float, float] | None:
    """The trade signalled by the last bar: (side, L, R, target), or None.

    ``bars`` holds hourly open, high, low, close. ``only_side`` (+1 or -1)
    restricts the search to demand or supply zones.
    """
    today = day[-1]
    first = int(np.searchsorted(day, today - ZONE_HISTORY_DAYS))
    hour_day = day[first:]
    hour_open, hour_high, hour_low, hour_close = bars[first:].T

    starts = np.flatnonzero(np.append(True, hour_day[1:] != hour_day[:-1]))
    ends = np.append(starts[1:], len(hour_day)) - 1
    days = hour_day[starts]
    n_days = len(days)
    first_t = ATR_DAYS + 1   # first day with a full ATR (each true range needs a previous close)
    if n_days <= first_t:
        return None
    day_open = hour_open[starts]
    day_high = np.maximum.reduceat(hour_high, starts)
    day_low = np.minimum.reduceat(hour_low, starts)
    day_close = hour_close[ends]

    day_range = day_high - day_low
    previous = day_close[:-1]
    true_range = np.maximum(
        day_range[1:], np.maximum(np.abs(day_high[1:] - previous), np.abs(day_low[1:] - previous))
    )
    # atr[k] is the ATR14 of day k + first_t: the mean true range of the 14 days before it.
    atr = np.convolve(true_range, np.full(ATR_DAYS, 1.0 / ATR_DAYS), "valid")[: n_days - first_t]

    body = day_close - day_open
    age = today - days[first_t:]
    size = day_range[first_t:]
    explosive = (
        (age >= 1)
        & (age <= MAX_AGE_DAYS)
        & (size > 0.0)
        & (size >= EXPLOSIVE_RANGE * atr)
        & (np.abs(body[first_t:]) >= EXPLOSIVE_BODY * size)
    )

    trend_up: bool | None = None
    for k in np.flatnonzero(explosive)[::-1]:   # most recently born first
        t = int(k) + first_t
        side = 1 if body[t] > 0.0 else -1
        if only_side != 0 and side != only_side:
            continue
        base = 0
        while base < MAX_BASE and day_range[t - 1 - base] <= atr[k]:
            base += 1
        if base == 0:
            continue
        top = float(day_high[t - base:t].max())
        bottom = float(day_low[t - base:t].min())
        height = top - bottom
        if height <= 0.0:
            continue
        near = top if side > 0 else bottom
        risk = (1.0 + STOP_BUFFER) * height
        stop = near - side * risk

        # The current bar must be the first one since the birth day to reach the zone.
        after = int(starts[t + 1]) if t + 1 < n_days else len(hour_day)
        if side > 0:
            if hour_low[-1] > near or np.min(hour_low[after:-1], initial=np.inf) <= near:
                continue
        elif hour_high[-1] < near or np.max(hour_high[after:-1], initial=-np.inf) >= near:
            continue

        if trend_up is None:
            trend_up = _trend_up(minute, day, bars[:, 3])
            if trend_up is None:
                return None
        with_trend = trend_up == (side > 0)
        reward = REWARD_WITH_TREND if with_trend else REWARD_AGAINST_TREND
        target = near + side * reward * risk

        if side > 0:
            if hour_low[-1] <= stop or hour_close[-1] >= target:
                continue
        elif hour_high[-1] >= stop or hour_close[-1] <= target:
            continue
        return side, near, risk, target
    return None


class Strategy(BaseStrategy):
    universe = ["BTC-USD", "ETH-USD", "LTC-USD"]
    rebalance = "I"
    decision_times = [f"{hour:02d}:00" for hour in range(1, 24)] + ["close"]
    bar = "60Min"
    fields = ["open", "high", "low", "close"]
    lookback = 24 * 400

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        values = prices.to_numpy(dtype=float)
        stamps = prices.index.values.astype("datetime64[m]").astype(np.int64)
        now = _minute(ctx.time)

        sized: dict[str, float] = {}   # open positions after this decision
        untouched: list[str] = []      # held coins with missing data
        changed = False

        for coin in self.universe:
            held = ctx.holdings.get(coin, 0.0)
            bars = values[:, [prices.columns.get_loc((name, coin)) for name in FIELDS]]
            minute = stamps
            valid = np.isfinite(bars).all(axis=1)
            if not valid.all():
                bars = bars[valid]
                minute = stamps[valid]
            if len(minute) == 0 or now - minute[-1] >= BAR_MINUTES:
                if held != 0.0:
                    untouched.append(coin)
                continue
            day = (minute - 1) // DAY_MINUTES   # bar END times: 24:00 belongs to the ending day

            if held == 0.0:
                setup = _find_setup(minute, day, bars)
                if setup is not None:
                    side, near, risk, _ = setup
                    sized[coin] = side * RISK_PER_TRADE * near / risk
                    changed = True
                continue

            side = 1 if held > 0.0 else -1
            signal = _minute(ctx.entry_date[coin].floor("60min"))
            i = int(np.searchsorted(minute, signal))
            setup = None
            if i < len(minute) and minute[i] == signal:
                setup = _find_setup(minute[: i + 1], day[: i + 1], bars[: i + 1], side)
            if setup is None:   # the zone is no longer inside the window
                changed = True
                continue

            _, near, risk, target = setup
            entry = ctx.entry_price[coin]
            stop = near - side * risk
            high = bars[:, 1]
            low = bars[:, 2]
            # Break-even: triggered by a bar after entry and before the current one.
            if side > 0:
                if np.max(high[i + 1:-1], initial=-np.inf) >= entry + risk:
                    stop = entry
                leave = low[-1] <= stop or high[-1] >= target
            else:
                if np.min(low[i + 1:-1], initial=np.inf) <= entry - risk:
                    stop = entry
                leave = high[-1] >= stop or low[-1] <= target
            if leave and i < len(minute) - 1:
                changed = True
            else:
                sized[coin] = side * RISK_PER_TRADE * near / risk

        if not changed:
            return None

        gross = sum(abs(weight) for weight in sized.values())
        room = max(MAX_GROSS - sum(abs(ctx.holdings[coin]) for coin in untouched), 0.0)
        scale = room / gross * (1.0 - 1e-12) if gross > room else 1.0
        return {
            coin: None if coin in untouched else float(sized.get(coin, 0.0) * scale)
            for coin in self.universe
        }
