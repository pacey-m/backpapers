"""QQQ opening-range breakout combined with overnight holding.

Paper: Nozaki, A. (2026), "Time-Sharing Intraday Momentum and Overnight
Anomalies on the Nasdaq-100: An Evaluation on Pre-2019 Data", Zenodo.
doi:10.5281/zenodo.25528851

Rules (meta.json "rules"):
1. Use 5-minute QQQ bars. Decisions are made at 09:35, 10:00, 10:30, 11:30,
   12:30, 13:30, 14:30, 15:30 and close-1 (15:59) US Eastern; each order fills
   one minute later.
2. At 09:35: set the target weight to 0. This exits the overnight long position
   carried from the previous day.
3. Opening range: the high and low of the 09:30-10:00 bars of the current day.
   From the 10:00 decision onward, compute the signal at each decision time. If
   the latest close is above the range high, the target is +1.0. If it is below
   the range low, the target is -1.0. If it is inside the range, keep the
   current position unchanged. The first signal is at the 10:00 decision.
4. At close-1 (15:59): set the target weight to +1.0 (long overnight). This
   replaces any intraday position, so the daytime position is always closed at
   the close and the overnight position is always long.
5. The sum of absolute weights is at most 1. Cash earns nothing.
6. The strategy is out of the market or short during part of the day, and is
   long during the overnight session.

Implementation notes
* Bars are indexed by their END time and a bar ending exactly at the decision
  time is complete, so the opening range is today's six bars ending 09:35 to
  10:00. If any of them is missing, the day's breakout logic is skipped
  (return None), as the extraction notes ask.
* At the 10:00 decision the latest close belongs to the opening range itself,
  so it cannot lie strictly outside it; in practice the first breakout can only
  fire from 10:30 on. This follows the rule literally.
* "close-1" is used rather than "15:59", so on early-close days the overnight
  long is set at 12:59 (clock-time decisions after the early close are skipped
  by the engine). The close-1 decision is recognised by its minute (:59), which
  none of the clock-time decisions has.
* When the target equals the current position's direction (e.g. already +1
  long from a breakout at close-1), nothing is sent (None), so the same weight
  is not re-traded at every decision; the held position keeps drifting.
* "Keep the current position unchanged" inside the range is returned as None.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "QQQ"
RANGE_END_MIN = 10 * 60      # opening range: bars ending up to 10:00
RANGE_BARS = 6               # 09:30-10:00 in 5-minute bars
EXIT_MIN = 9 * 60 + 35       # 09:35 decision
LONG = 1.0
SHORT = -1.0


class Strategy(BaseStrategy):
    universe = ["QQQ"]
    rebalance = "I"
    decision_times = ["09:35", "10:00", "10:30", "11:30", "12:30",
                      "13:30", "14:30", "15:30", "close-1"]
    bar = "5Min"
    fields = ["high", "low", "close"]
    lookback = 120

    def _target(self, target: float, ctx: Context) -> dict[str, float] | None:
        held = float(ctx.holdings.get(TICKER, 0.0))
        if target == 0.0:
            return None if held == 0.0 else {TICKER: 0.0}
        if held * target > 0.0:
            return None
        return {TICKER: target}

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        t = ctx.time
        if t is None:
            return None
        minute_of_day = t.hour * 60 + t.minute

        # close-1: go (or stay) long overnight.
        if t.minute == 59:
            return self._target(LONG, ctx)

        # 09:35: exit the overnight long.
        if minute_of_day == EXIT_MIN:
            return self._target(0.0, ctx)

        if minute_of_day < RANGE_END_MIN:
            return None

        idx = prices.index
        today = idx.normalize() == t.normalize()
        bar_min = idx.hour * 60 + idx.minute
        in_range = today & (bar_min <= RANGE_END_MIN)
        if int(in_range.sum()) < RANGE_BARS:
            return None

        high = prices["high"][TICKER][in_range]
        low = prices["low"][TICKER][in_range]
        range_high = float(high.max())
        range_low = float(low.min())
        last_close = float(prices["close"][TICKER].iloc[-1])
        if not all(math.isfinite(x) for x in (range_high, range_low, last_close)):
            return None

        if last_close > range_high:
            return self._target(LONG, ctx)
        if last_close < range_low:
            return self._target(SHORT, ctx)
        return None
