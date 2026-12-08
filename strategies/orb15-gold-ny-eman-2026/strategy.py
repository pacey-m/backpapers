"""15-minute opening range breakout on gold (New York session).

Paper: Eman, A. (2026), "Historical Performance Evaluation of a Mechanical
15-Minute Opening Range Breakout Strategy in the XAU/USD Market During the New
York Session (2016-2025)", SSRN. doi:10.2139/ssrn.7705242

Rules (meta.json "rules"):
1. Trade GLD intraday, using 15-minute bars of regular-hours data (09:30-16:00
   US Eastern).
2. Opening range: the high and low of the 09:30-09:45 bar each day (OR_high,
   OR_low).
3. Decision times are every 15 minutes from 10:00 to 15:45, plus close-1
   (15:59). At each 15-minute decision time, the bar just completed is the one
   ending at that time.
4. Entry: while flat and no trade has yet been taken that day, at a 15-minute
   decision time:
   - Go long 100% of NAV if the completed bar's close is above OR_high.
   - Go short 100% of NAV if the completed bar's close is below OR_low.
   - Otherwise do nothing.
   - The order fills one minute later.
   - At most one trade per day: after a trade is closed, no new entry that day.
5. Long: E = close of the signal bar, S = OR_low, R = E - S, T = E + 2.3*R.
6. Short: E = close of the signal bar, S = OR_high, R = S - E, T = E - 2.3*R.
7. Exit check, at each later 15-minute decision time while a position is open,
   using the bar just completed:
   - Long: exit to flat if the bar's low <= S (stop) or its high >= T (target).
   - Short: exit to flat if the bar's high >= S or its low <= T.
   - If both levels were touched in the same bar, treat it as a stop.
   - The exit fills one minute later.
8. End of day: any position still open at the close-1 decision is closed, so
   nothing is held overnight.
9. When flat, the capital sits in cash.

Implementation notes
* The contract forbids state on ``self``, so E, S, T and the "traded today"
  flag are rebuilt from today's bars on every call. Because the strategy is
  always flat at the start of a session and takes at most one trade a day, the
  day's signal bar is the first completed bar after the opening-range bar whose
  close lies outside the range. If that bar is earlier than the bar just
  completed and we are flat, the day's trade has already happened (or been
  closed), so no new entry is made.
* The current position is read from ``ctx.holdings``.
* The close-1 decision is recognised because the last completed bar does not
  end at ``ctx.time`` (at 15:59 the last 15-minute bar ends 15:45; on half-days
  close-1 is 12:59 and the last bar ends 12:45). It closes any open position.
* A day is skipped if its first bar is not the 09:30-09:45 bar or if
  OR_high == OR_low. Entries with R <= 0 are skipped (cannot occur otherwise).
* Stops and targets are checked only on completed 15-minute bars at decision
  times; exits fill one minute later, not at the stop or target level.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "GLD"
TARGET_R = 2.3
SIZE = 1.0
OR_END_HOUR = 9
OR_END_MINUTE = 45


def _decision_times() -> list[str]:
    times = []
    for minutes in range(10 * 60, 15 * 60 + 46, 15):
        times.append(f"{minutes // 60:02d}:{minutes % 60:02d}")
    times.append("close-1")
    return times


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "I"
    decision_times = _decision_times()
    bar = "15Min"
    fields = ["high", "low", "close"]
    lookback = 40

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        held = float(ctx.holdings.get(TICKER, 0.0))
        flat_or_none = {TICKER: 0.0} if held != 0.0 else None

        if len(prices) == 0 or ctx.time is None:
            return flat_or_none

        index = prices.index
        last_time = index[-1]
        # close-1 decision (no bar ends at the decision time): be flat overnight.
        if last_time != ctx.time:
            return flat_or_none

        today = last_time.normalize()
        day_mask = index.normalize() == today
        high = prices["high"][TICKER][day_mask]
        low = prices["low"][TICKER][day_mask]
        close = prices["close"][TICKER][day_mask]
        if len(close) < 2:
            return flat_or_none

        or_time = close.index[0]
        if or_time.hour != OR_END_HOUR or or_time.minute != OR_END_MINUTE:
            return flat_or_none
        or_high = float(high.iloc[0])
        or_low = float(low.iloc[0])
        if not (or_high > or_low):
            return flat_or_none

        # First breakout bar of the day = the day's (only) signal bar.
        after = close.iloc[1:]
        breakout = (after > or_high) | (after < or_low)
        if not bool(breakout.any()):
            return flat_or_none
        signal_pos = int(breakout.to_numpy().argmax()) + 1
        signal_close = float(close.iloc[signal_pos])
        last_pos = len(close) - 1

        if held == 0.0:
            if signal_pos != last_pos:
                return None  # today's trade already taken (or no new signal)
            if signal_close > or_high:
                if signal_close - or_low <= 0.0:
                    return None
                return {TICKER: SIZE}
            if signal_close - or_high >= 0.0 or or_high - signal_close <= 0.0:
                return None
            return {TICKER: -SIZE}

        # Holding: check stop and target on the bar just completed.
        if last_pos <= signal_pos:
            return None
        bar_high = float(high.iloc[-1])
        bar_low = float(low.iloc[-1])
        if held > 0.0:
            stop = or_low
            target = signal_close + TARGET_R * (signal_close - stop)
            if bar_low <= stop or bar_high >= target:
                return {TICKER: 0.0}
        else:
            stop = or_high
            target = signal_close - TARGET_R * (stop - signal_close)
            if bar_high >= stop or bar_low <= target:
                return {TICKER: 0.0}
        return None
