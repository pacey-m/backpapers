"""Nasdaq noise-area intraday momentum (QQQ, 30-minute bars).

Paper: Taylor-Casamayor (2026), "Do Popular Day-Trading Strategies Work",
Zenodo. doi:10.5281/zenodo.25508780

Rules (meta.json "rules"):
1. Decision times: every 30 minutes from 10:00 to 15:30 US Eastern, using
   30-minute bars. Orders fill one minute later, per the engine. Positions are
   flat overnight.
2. At each decision time t, compute the day's move m = |price_t / open_today - 1|,
   where open_today is the 09:30 open and price_t is the latest bar close.
3. Compute sigma_t as the mean, over the previous 14 sessions, of
   |close at time t / open on that day - 1|, taken at the same time of day t.
4. Noise-area boundaries: upper = open_today * (1 + sigma_t) and
   lower = open_today * (1 - sigma_t).
5. If price_t > upper, target weight +1.0 (long QQQ). If price_t < lower, target
   weight -1.0 (short QQQ). If price_t is inside the area, go flat (weight 0).
   Re-evaluate at every decision time, so a position can reverse or exit when
   price re-enters the area.
6. At the 'close-1' decision all positions are flattened (weight 0). No new
   entries are made after 15:30.
7. Expected to be out of the market a large part of the day, since price is
   often inside the noise area.

Implementation notes
* Bars are indexed by their end time, so at decision time t the latest bar is
  the one ending at t; its close is price_t. open_today is the open of the
  day's first bar (the 09:30 open). A day's "close at time t" is the close of
  its bar ending at t.
* sigma_t uses the 14 completed sessions before today (today excluded). If the
  window holds fewer than 14 prior sessions, stay flat. A prior session without
  a bar ending at t (an early-close day) is skipped in the mean, the simplest
  reading; if none of the 14 has one, stay flat.
* If the latest bar is not today's bar ending at t (should not happen), stay flat.
* When the target has the same direction as the position already held, the
  position is kept (None) rather than re-sized to exactly +/-1.0 every 30
  minutes, so drift is not traded. A change of direction or an exit trades.
* "close-1" (15:59, or one minute before an early close) flattens; any decision
  time other than the 10:00-15:30 grid is treated as that flattening decision.
* lookback = 260 bars (20 regular sessions of 13 bars) covers today plus 14
  prior sessions.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "QQQ"
SIGMA_DAYS = 14
LONG_WEIGHT = 1.0
SHORT_WEIGHT = -1.0
ENTRY_TIMES = [
    "10:00", "10:30", "11:00", "11:30", "12:00", "12:30",
    "13:00", "13:30", "14:00", "14:30", "15:00", "15:30",
]
ENTRY_MINUTES = {int(s[:2]) * 60 + int(s[3:]) for s in ENTRY_TIMES}


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "I"
    lookback = 260
    decision_times = ENTRY_TIMES + ["close-1"]
    bar = "30Min"
    fields = ["open", "close"]

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        t = ctx.time
        tod = t.hour * 60 + t.minute
        target = self._signal(prices, t, tod) if tod in ENTRY_MINUTES else 0.0

        current = float(ctx.holdings.get(TICKER, 0.0))
        if np.sign(current) == np.sign(target):
            return None
        return {TICKER: float(target)}

    def _signal(self, prices: pd.DataFrame, t: pd.Timestamp, tod: int) -> float:
        if len(prices) == 0:
            return 0.0
        opens = prices["open"][TICKER]
        closes = prices["close"][TICKER]
        idx = prices.index
        days = idx.normalize()
        bar_min = np.asarray(idx.hour * 60 + idx.minute)

        today = days[-1]
        if today.date() != t.date() or bar_min[-1] != tod:
            return 0.0

        day_open = opens.groupby(days).first()
        at_t = closes[bar_min == tod]
        close_at_t = at_t.groupby(days[bar_min == tod]).last()

        unique_days = pd.DatetimeIndex(day_open.index)
        prev_days = unique_days[unique_days < today][-SIGMA_DAYS:]
        if len(prev_days) < SIGMA_DAYS:
            return 0.0

        moves = (close_at_t.reindex(prev_days) / day_open.reindex(prev_days) - 1.0).abs()
        moves = moves.replace([np.inf, -np.inf], np.nan).dropna()
        if len(moves) == 0:
            return 0.0
        sigma = float(moves.mean())

        open_today = float(day_open[today])
        price_t = float(closes.iloc[-1])
        if not (np.isfinite(sigma) and np.isfinite(open_today) and np.isfinite(price_t)):
            return 0.0
        if open_today <= 0.0:
            return 0.0

        upper = open_today * (1.0 + sigma)
        lower = open_today * (1.0 - sigma)
        if price_t > upper:
            return LONG_WEIGHT
        if price_t < lower:
            return SHORT_WEIGHT
        return 0.0
