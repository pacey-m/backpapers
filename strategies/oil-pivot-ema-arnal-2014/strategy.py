"""Intraday crude oil pivot break with EMA crossover (USO).

Paper: Arnal, A. F., Patrick, E. A. and Ebi, C. (2014), "Investment Trading and
Strategy Development", Digital WPI. https://digitalcommons.wpi.edu/iqp-all/1639

Rules (meta.json "rules"):
1. Trade USO using regular-hours intraday data. Signals are read from 15-minute
   bars aligned to 09:30 US Eastern. Open positions are checked every 5 minutes
   from 09:45 to 12:00 (the 5-minute check is our choice; the authors use a
   2-minute chart to trade and a 15-minute chart for setups).
2. On the 15-minute closes compute exponential moving averages of length 7 and
   20 (smoothing 2/(length+1), running continuously across sessions; that
   continuity is our choice). Let gap = EMA7 minus EMA20.
3. Each day compute the Woodie pivot from the previous regular session of USO:
   P = (previous high + previous low + 2 x previous open) / 4. P stays fixed for
   the whole day.
4. Long entry, tested when a 15-minute bar completes (09:45, 10:00, ... 11:45)
   and no position is open: the bar's close is above P, the prior close was at
   or below P, gap is positive and gap is larger than on the previous 15-minute
   bar. For the first bar of the day the 'prior close' is that bar's open (the
   exact definitions of a break and of the averages opening up are our choice).
5. Short entry, the mirror image at the same times: the bar's close is below P,
   the prior close was at or above P, gap is negative and gap is smaller (more
   negative) than on the previous 15-minute bar.
6. New entries are made only from 09:45 to 11:45, and any open position is
   closed at the 12:00 decision. The authors trade from 7:00 to 12:00; the part
   before 09:30 is not available.
7. At each 5-minute check, close the position if its return from the entry
   price, signed by direction, is at least +0.10% (profit target of 10 ticks) or
   at most -0.10% (stop of 10 ticks). One tick is 1 cent on oil near $100, read
   as 0.01% (our choice of conversion). Otherwise return 'no change'. After an
   exit a later fresh signal may open a new position; no new entry is made at
   the same decision as an exit (our choice).
8. Position weight is +2.0 for a long and -2.0 for a short, the engine's
   maximum, as the nearest match to the authors' heavily leveraged position of
   about 10 contracts on $100,000. With no position the weight is 0.

Implementation notes
* 5-minute bars are requested and grouped into 15-minute bars (09:30-09:45,
  09:45-10:00, ...). A 15-minute bar is used only once its end time is reached.
* The EMAs run over the 15-minute closes in a trailing window of 800 5-minute
  bars (more than 200 15-minute bars), seeded with the window's first close.
* The target and stop are checked on 5-minute closes only, so they are
  close-based and can be overshot.
* A position still open on a later day (a missed 12:00 decision) is closed at
  the first decision.
* No entry is made without a previous session or with fewer than 20 15-minute
  bars.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "USO"
FAST_EMA = 7
SLOW_EMA = 20
MIN_SIGNAL_BARS = 20
SIGNAL_MINUTES = 15
BARRIER = 0.001
WEIGHT = 2.0
SESSION_OPEN = 9 * 60 + 30
FIRST_ENTRY = 9 * 60 + 45
LAST_ENTRY = 11 * 60 + 45
EXIT_MINUTE = 12 * 60


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "I"
    bar = "5Min"
    fields = ["open", "high", "low", "close"]
    lookback = 800
    decision_times = [f"{m // 60:02d}:{m % 60:02d}" for m in range(FIRST_ENTRY, EXIT_MINUTE + 1, 5)]

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        now = ctx.time
        minute = now.hour * 60 + now.minute
        position = ctx.holdings.get(TICKER, 0.0)
        if position != 0.0:
            return self._exit(prices, ctx, position, minute)
        if not FIRST_ENTRY <= minute <= LAST_ENTRY or (minute - SESSION_OPEN) % SIGNAL_MINUTES:
            return None
        direction = self._entry_signal(prices, now, minute)
        if direction == 0:
            return None
        return {TICKER: direction * WEIGHT}

    def _exit(self, prices: pd.DataFrame, ctx: Context, position: float,
              minute: int) -> dict[str, float] | None:
        if minute >= EXIT_MINUTE or ctx.entry_date[TICKER].date() < ctx.time.date():
            return {TICKER: 0.0}
        close = prices[("close", TICKER)].to_numpy(dtype=float)
        last = float(close[np.isfinite(close)][-1])
        side = 1.0 if position > 0.0 else -1.0
        move = side * (last / ctx.entry_price[TICKER] - 1.0)
        if move >= BARRIER or move <= -BARRIER:
            return {TICKER: 0.0}
        return None

    def _entry_signal(self, prices: pd.DataFrame, now: pd.Timestamp, minute: int) -> int:
        """+1 for a long entry, -1 for a short entry, 0 for none."""
        table = np.column_stack([prices[(name, TICKER)].to_numpy(dtype=float) for name in self.fields])
        valid = np.isfinite(table).all(axis=1)
        index = prices.index[valid]
        if len(index) == 0 or index[-1].date() != now.date():
            return 0
        open_, high, low, close = table[valid].T

        day = index.day.to_numpy()
        end_minute = index.hour.to_numpy() * 60 + index.minute.to_numpy()
        slot = (end_minute - SESSION_OPEN - 1) // SIGNAL_MINUTES
        if SESSION_OPEN + (int(slot[-1]) + 1) * SIGNAL_MINUTES != minute:
            return 0

        # First and last 5-minute row of each 15-minute bar, and first row of each session.
        new_day = day[1:] != day[:-1]
        new_bar = new_day | (slot[1:] != slot[:-1])
        first = np.flatnonzero(np.r_[True, new_bar])
        last = np.r_[first[1:] - 1, len(close) - 1]
        day_first = np.flatnonzero(np.r_[True, new_day])
        if len(first) < MIN_SIGNAL_BARS or len(day_first) < 2:
            return 0

        previous, today = int(day_first[-2]), int(day_first[-1])
        pivot = (high[previous:today].max() + low[previous:today].min() + 2.0 * open_[previous]) / 4.0

        bar_closes = pd.Series(close[last])
        fast = bar_closes.ewm(span=FAST_EMA, adjust=False).mean()
        slow = bar_closes.ewm(span=SLOW_EMA, adjust=False).mean()
        gap = (fast - slow).to_numpy()

        bar_close = close[-1]
        # The first bar of the day is compared with its own open.
        prior_close = close[last[-2]] if first[-1] > today else open_[first[-1]]

        if bar_close > pivot and prior_close <= pivot and gap[-1] > 0.0 and gap[-1] > gap[-2]:
            return 1
        if bar_close < pivot and prior_close >= pivot and gap[-1] < 0.0 and gap[-1] < gap[-2]:
            return -1
        return 0
