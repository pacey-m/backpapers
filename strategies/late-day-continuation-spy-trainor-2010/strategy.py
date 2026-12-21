"""Last-30-minute continuation of the day's move on SPY.

Paper: Trainor, W. J. (2010), "Do Leveraged ETFs Increase Volatility",
Technology and Investment 1(3), 215-220. doi:10.4236/ti.2010.13026

Rules (meta.json "rules"):
1. Universe: SPY only. Use 30-minute bars during regular hours
   (09:30-16:00 US Eastern).
2. Decision time 1 (15:30): compute the return from the day's 09:30 open price
   to the 15:30 price (the close of the 15:00-15:30 bar, or the 15:30 bar open).
3. If that return is greater than 0, target weight +1.0 in SPY. If it is less
   than 0, target weight -1.0. If it is exactly 0, stay flat. The order fills
   one minute later.
4. Decision time 2 ('close-1'): target weight 0, so the position is closed at
   the close. The strategy is flat overnight.
5. No stops. One trade at most per day.
6. Expected to be in the market about 7% of the time (the last 30 minutes of
   each session), so most days are flat by construction.

Implementation notes
* Bars are 30 minutes with fields open and close, indexed by bar END time. At
  the 15:30 decision the last completed bar ends at 15:30, so its close is the
  15:30 price. The day's open is the open of the day's first bar (ending 10:00).
* If the day's 10:00 bar or 15:30 bar is missing (data gap), or a price is not
  a positive finite number, no position is taken that day (return None).
* Early-close days: the engine skips the 15:30 decision (it falls after the
  close), so no trade happens; the 'close-1' exit still runs. This matches the
  extraction note "skip half-day sessions".
* At 'close-1' the position is closed with {}; if nothing is held, None is
  returned so no order is sent.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "SPY"
WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["SPY"]
    rebalance = "I"
    decision_times = ["15:30", "close-1"]
    bar = "30Min"
    fields = ["open", "close"]
    lookback = 20

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        t = ctx.time
        is_entry = t is not None and t.hour == 15 and t.minute == 30
        if not is_entry:
            # 'close-1': flatten if anything is held.
            return {} if ctx.holdings else None

        if len(prices) == 0:
            return None
        day = prices.index.normalize()
        today = prices.loc[day == day[-1]]
        first_end, last_end = today.index[0], today.index[-1]
        if not (first_end.hour == 10 and first_end.minute == 0):
            return None
        if not (last_end.hour == 15 and last_end.minute == 30):
            return None
        if last_end.normalize() != t.normalize():
            return None

        day_open = float(today["open"][TICKER].iloc[0])
        price_1530 = float(today["close"][TICKER].iloc[-1])
        if not (math.isfinite(day_open) and math.isfinite(price_1530)):
            return None
        if day_open <= 0.0 or price_1530 <= 0.0:
            return None

        ret = price_1530 / day_open - 1.0
        if ret > 0.0:
            return {TICKER: WEIGHT}
        if ret < 0.0:
            return {TICKER: -WEIGHT}
        return {TICKER: 0.0}
