"""Narrow-box opening-range breakout on the Nasdaq 100 (QQQ).

Paper: Klinger, W. (2026), "Opening-Range Breakouts Across 29 Markets:
Out-of-Sample Evidence and the Same-Bar Ambiguity Bias in Intraday Backtests",
Zenodo. doi:10.5281/zenodo.25252521

Rules (meta.json "rules"):
1. Use 5-minute bars of QQQ. Decision times are 10:00, then every 5 minutes
   through 15:50 US Eastern, plus 'close-1' for the final exit.
2. Opening box: the high and low of the 09:30-10:00 bars (the six 5-minute
   bars). At the 10:00 decision, box height = high minus low.
3. Narrow-box filter: trade the day only if box height is at or below 25% of
   the average daily high-low range of the previous 20 sessions (computed from
   the intraday bars). Otherwise stay flat all day.
4. Entry: at a decision time from 10:00 to 15:30, if flat and no trade has been
   taken yet today, go long with weight +1.0 when the latest 5-minute bar
   closes above the box high. Go short with weight -1.0 when it closes below
   the box low. The order fills one minute later. Take at most one trade per day.
5. If a single bar's high is above the box high and its low is below the box
   low, treat the day as ambiguous and skip it; stay flat and take no trade
   that day.
6. Stop: while in a trade, exit to flat if a decision-time bar closes back on
   the opposite side of the box (long: close below the box low; short: close
   above the box high).
7. Exit: close any open position at the 'close-1' decision so the strategy is
   flat overnight.
8. No position is held overnight. Expected time in the market is well under
   half of all days, because of the narrow-box filter.

Implementation notes
* No state is kept between calls: on every decision the day's bars seen so far
  are replayed bar by bar (each bar ending 10:00-15:50 is a decision bar) to
  rebuild "trade taken", "ambiguous" and the position, then the current bar's
  action is applied. Fills come one minute after each 5-minute decision, so the
  replayed position matches the engine's.
* The box needs all six bars ending 09:35-10:00; if any is missing, stay flat.
* Daily range = max high - min low of each prior session's regular-hours bars.
  The last 20 prior sessions in the window are used (the oldest, possibly
  truncated, session is never among them); with fewer than 20, stay flat.
* Ambiguity (rule 5) is checked on every decision bar after 10:00 (box bars
  cannot exceed the box). Simplest reading: once an ambiguous bar appears the
  day is skipped from then on - any open position is closed and no trade is
  taken for the rest of the day.
* Entries and stops are decided on 5-minute bar closes only (close-based stop).
* The 'close-1' decision is recognised as the only decision whose minute is
  not a multiple of 5 (15:59, or 12:59 on early-close days).
* lookback = 1800 five-minute bars (about 23 sessions of 78 bars), enough for
  today's bars plus 20 complete prior sessions.
* Returns None when the target position equals the current one, so nothing is
  re-traded.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "QQQ"
BOX_END_MIN = 10 * 60            # box bars end at or before 10:00
BOX_BARS = 6
LAST_ENTRY_MIN = 15 * 60 + 30    # entries allowed through 15:30
LAST_DECISION_MIN = 15 * 60 + 50 # regular decisions through 15:50
RANGE_SESSIONS = 20
NARROW_FRACTION = 0.25
WEIGHT = 1.0

DECISION_TIMES = [
    f"{m // 60:02d}:{m % 60:02d}" for m in range(BOX_END_MIN, LAST_DECISION_MIN + 1, 5)
] + ["close-1"]


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "I"
    decision_times = DECISION_TIMES
    bar = "5Min"
    fields = ["high", "low", "close"]
    lookback = 1800

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        current = float(ctx.holdings.get(TICKER, 0.0))
        is_final = ctx.time is None or ctx.time.minute % 5 != 0
        target = 0.0 if is_final else self._target(prices)
        if (target == 0.0 and current == 0.0) or (target * current > 0.0):
            return None
        return {TICKER: float(target)}

    def _target(self, prices: pd.DataFrame) -> float:
        high = prices["high"][TICKER]
        low = prices["low"][TICKER]
        close = prices["close"][TICKER]
        if len(close) == 0:
            return 0.0
        dates = prices.index.normalize()
        today = dates[-1]
        is_today = dates == today
        minutes = prices.index.hour * 60 + prices.index.minute

        # Opening box from the six bars ending 09:35-10:00.
        box_mask = is_today & (minutes <= BOX_END_MIN)
        if int(box_mask.sum()) != BOX_BARS:
            return 0.0
        box_hi = float(high[box_mask].max())
        box_lo = float(low[box_mask].min())
        if not (box_hi == box_hi and box_lo == box_lo):  # NaN check
            return 0.0

        # Narrow-box filter against the previous 20 sessions' average range.
        prior = ~is_today
        day_hi = high[prior].groupby(dates[prior]).max()
        day_lo = low[prior].groupby(dates[prior]).min()
        ranges = (day_hi - day_lo).dropna()
        if len(ranges) < RANGE_SESSIONS:
            return 0.0
        avg_range = float(ranges.iloc[-RANGE_SESSIONS:].mean())
        if not avg_range > 0.0 or (box_hi - box_lo) > NARROW_FRACTION * avg_range:
            return 0.0

        # Replay today's decision bars to rebuild the day's state.
        dec_mask = is_today & (minutes >= BOX_END_MIN) & (minutes <= LAST_DECISION_MIN)
        pos = 0.0
        taken = False
        for m, h, l, c in zip(minutes[dec_mask], high[dec_mask], low[dec_mask], close[dec_mask]):
            if h > box_hi and l < box_lo:
                return 0.0  # ambiguous day: flat, no trade for the rest of the day
            if pos > 0.0 and c < box_lo:
                pos = 0.0
            elif pos < 0.0 and c > box_hi:
                pos = 0.0
            elif pos == 0.0 and not taken and m <= LAST_ENTRY_MIN:
                if c > box_hi:
                    pos, taken = WEIGHT, True
                elif c < box_lo:
                    pos, taken = -WEIGHT, True
        return pos
