"""Opening gap direction with opening-range breakout on the Nasdaq-100 (QQQ).

Paper: Marx, L. J. (2026), "The Opening Gap and Intraday Breakouts in
Nasdaq-100 Futures: Day Selection, Replication and Data Quality", SSRN Working
Paper. doi:10.2139/ssrn.7740185

Rules (meta.json "rules"):
1. Use QQQ regular-hours 5-minute bars (09:30-16:00 US Eastern). Decision
   times: every 5 minutes from 09:45 to 15:55 inclusive, plus 'close-1' for
   the exit.
2. Gap: at 09:45, compute gap = (open of the first 09:30 bar today) /
   (previous session's 16:00 close) - 1. If gap > 0 the day's allowed
   direction is long; if gap < 0 it is short; if gap is exactly 0, do not
   trade that day.
3. Opening range: the highest high and lowest low of the three 5-minute bars
   covering 09:30-09:45.
4. Entry: at each decision time from 09:45 to 15:50, if no trade has been made
   yet today, check the close of the most recently completed 5-minute bar. If
   the direction is long and that close is above the opening-range high, set
   the QQQ weight to +1.0. If the direction is short and that close is below
   the opening-range low, set the QQQ weight to -1.0. Breakouts against the
   gap direction are ignored.
5. At most one entry per day. Once in a position, keep it unchanged (no
   stop-loss, no profit target) until the exit.
6. Exit: at 'close-1' (15:59), set the QQQ weight to 0 so the position is flat
   at the close. No position is held overnight.
7. When no breakout in the gap direction occurs by 15:50, stay in cash all
   day. Uninvested capital earns nothing.

Implementation notes
* No state is kept on ``self``. The day's direction and opening range are
  recomputed from ``prices`` at every decision. "No trade made yet today" is
  read from ``ctx.holdings``: the only exit is at 'close-1', so within a
  session a position, once entered, is held until the close. While a position
  is held, every decision except 'close-1' returns None (no change).
* Bars are indexed by END time: the 09:30 bar is the one ending 09:35, and the
  opening range is the bars ending 09:35, 09:40 and 09:45. The previous
  session's close is the close of its last bar (16:00, or the early close).
  The first session in the window, which has no prior close, is not traded.
* The 'close-1' decision is the only one not on a 5-minute mark, which is how
  it is recognised (15:59, or 12:59 on half days). It returns weight 0 if a
  position is held, else None.
* The 15:55 decision is listed in the rules but never enters (entries stop at
  15:50), so it always returns None.
* Half days (13:00 close): per the extraction notes, no entry in the last 10
  minutes, so the last entry decision is 12:50. Half days are identified by
  the regular NYSE schedule: July 3 and December 24 when they fall Monday to
  Thursday, and the Friday after Thanksgiving. Clock decision times after the
  early close are skipped by the engine.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "QQQ"
RANGE_BARS = 3                 # bars ending 09:35, 09:40, 09:45
FIRST_ENTRY = 9 * 60 + 45      # 09:45
LAST_ENTRY = 15 * 60 + 50      # 15:50
EARLY_LAST_ENTRY = 12 * 60 + 50  # 12:50 on 13:00-close days
WEIGHT = 1.0


def _decision_times() -> list[str]:
    times = []
    m = FIRST_ENTRY
    while m <= 15 * 60 + 55:
        times.append(f"{m // 60:02d}:{m % 60:02d}")
        m += 5
    times.append("close-1")
    return times


def _is_early_close(t: pd.Timestamp) -> bool:
    dow = t.day_of_week  # Monday = 0
    if t.month == 7 and t.day == 3 and dow <= 3:
        return True
    if t.month == 12 and t.day == 24 and dow <= 3:
        return True
    # Friday after the fourth Thursday of November
    return t.month == 11 and dow == 4 and 23 <= t.day <= 29


class Strategy(BaseStrategy):
    universe = ["QQQ"]
    rebalance = "I"
    decision_times = _decision_times()
    bar = "5Min"
    fields = ["open", "high", "low", "close"]
    lookback = 200

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        t = ctx.time
        if t is None:
            return None
        held = ctx.holdings.get(TICKER, 0.0) != 0.0
        minutes = t.hour * 60 + t.minute

        # 'close-1' exit: the only decision not on a 5-minute mark.
        if minutes % 5 != 0:
            return {TICKER: 0.0} if held else None

        # At most one entry per day; hold unchanged until the exit.
        if held:
            return None

        last_entry = EARLY_LAST_ENTRY if _is_early_close(t) else LAST_ENTRY
        if minutes < FIRST_ENTRY or minutes > last_entry:
            return None

        dates = prices.index.date
        today = t.date()
        today_mask = dates == today
        prior_mask = dates < today
        today_bars = prices[today_mask]
        prior_bars = prices[prior_mask]
        if len(today_bars) < RANGE_BARS or len(prior_bars) == 0:
            return None
        first_end = today_bars.index[0]
        if first_end.hour != 9 or first_end.minute != 35:
            return None

        prev_close = float(prior_bars["close"][TICKER].iloc[-1])
        day_open = float(today_bars["open"][TICKER].iloc[0])
        if not (math.isfinite(prev_close) and math.isfinite(day_open)) or prev_close <= 0.0:
            return None
        gap = day_open / prev_close - 1.0
        if gap == 0.0:
            return None

        opening = today_bars.iloc[:RANGE_BARS]
        range_high = float(opening["high"][TICKER].max())
        range_low = float(opening["low"][TICKER].min())
        last_close = float(today_bars["close"][TICKER].iloc[-1])
        if not all(math.isfinite(x) for x in (range_high, range_low, last_close)):
            return None

        if gap > 0.0 and last_close > range_high:
            return {TICKER: WEIGHT}
        if gap < 0.0 and last_close < range_low:
            return {TICKER: -WEIGHT}
        return None
