"""Open gap plus morning breakout on index ETFs (temporal trading functionalities).

Paper: Basdekidou, V. (2016), "IPO Trading with Short-term & Intraday Temporal
Functionalities", Business and Economics Journal. doi:10.4172/2151-6219.1000257

Rules (meta.json "rules"):
1. Decision times (US Eastern): 10:30 and close-1 (one minute before the close).
   Use 30-minute bars.
2. For each ETF, gap = today's first-bar open / previous session's close - 1.
   Opening range = high and low of the 09:30-10:00 bar.
3. At 10:30, if the ETF is flat, gap >= +0.25% and the latest close is above the
   opening-range high, go long. If gap <= -0.25% and the latest close is below
   the opening-range low, go short. Otherwise stay flat.
4. Each ETF that qualifies gets weight +/-1/3 of NAV, so the maximum gross
   exposure is 1.0. Cash earns nothing.
5. At close-1, close all positions. No overnight holding. Maximum one entry per
   ETF per day.
6. Expected to be in the market only on days with a qualifying gap and breakout,
   so mostly flat.

Implementation notes
* Bars are indexed by their END time. At the 10:30 decision the last completed
  bars of the day are the one ending 10:00 (09:30-10:00, the opening range and
  the source of today's open) and the one ending 10:30 (its close is the
  "latest close"). The fill is one minute later, at 10:31.
* The previous session's close is the close of the last bar of the prior
  session in the window (the regular-session close, early closes included).
* If any of these bars is missing or not finite for an ETF, that ETF is skipped
  for the day (stays flat).
* "If the ETF is flat" is read as applying to both the long and the short entry;
  a held ETF is left untouched (None). Since all positions are closed at close-1
  and there is only one entry decision a day, there is at most one entry per ETF
  per day.
* At close-1 everything is closed ({}), or nothing is sent (None) when flat, so
  no needless trades are made.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

GAP_THRESHOLD = 0.0025
SLICE = 1.0 / 3.0
ENTRY_HOUR, ENTRY_MINUTE = 10, 30


class Strategy(BaseStrategy):
    universe = ["SPY", "QQQ", "IWM"]
    rebalance = "I"
    decision_times = ["10:30", "close-1"]
    bar = "30Min"
    fields = ["open", "high", "low", "close"]
    lookback = 40

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        t = ctx.time
        if t is None:
            return None
        if not (t.hour == ENTRY_HOUR and t.minute == ENTRY_MINUTE):
            # close-1: flatten everything, or do nothing if already flat.
            return {} if ctx.holdings else None

        index = prices.index
        days = index.normalize()
        today = t.normalize()
        today_mask = days == today
        prev_mask = days < today
        today_idx = index[today_mask]
        if not prev_mask.any() or len(today_idx) < 2:
            return None
        first_ts = today_idx[0]
        last_ts = today_idx[-1]
        if not (first_ts.hour == 10 and first_ts.minute == 0):
            return None
        if not (last_ts.hour == 10 and last_ts.minute == 30):
            return None
        prev_ts = index[prev_mask][-1]

        out: dict[str, float | None] = {}
        for tk in self.universe:
            if ctx.holdings.get(tk, 0.0) != 0.0:
                continue
            try:
                day_open = float(prices["open"][tk].loc[first_ts])
                or_high = float(prices["high"][tk].loc[first_ts])
                or_low = float(prices["low"][tk].loc[first_ts])
                latest = float(prices["close"][tk].loc[last_ts])
                prev_close = float(prices["close"][tk].loc[prev_ts])
            except (KeyError, TypeError, ValueError):
                continue
            vals = (day_open, or_high, or_low, latest, prev_close)
            if not all(math.isfinite(v) for v in vals) or prev_close <= 0.0:
                continue
            gap = day_open / prev_close - 1.0
            if gap >= GAP_THRESHOLD and latest > or_high:
                out[tk] = SLICE
            elif gap <= -GAP_THRESHOLD and latest < or_low:
                out[tk] = -SLICE

        if not out:
            return None
        for tk in self.universe:
            if tk not in out:
                out[tk] = None
        return out
