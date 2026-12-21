"""Lunar phase timing of US REITs.

Paper: Lee, M-T., Lee, M-L., Chiu, B-H. and Lee, C-L. (2014), "Do lunar phases
affect US REIT returns?", Investment Analysts Journal.
doi:10.1080/10293523.2014.11082570

Rules (meta.json "rules"):
1. Compute the lunar phase for each session date from the mean synodic month:
   age = ((date - 2000-01-06 18:14 UTC) in days) modulo 29.530588853. Use the
   decision date at 00:00 UTC for the date.
2. Waxing window (new moon to full moon): age < 14.765 days. Waning window:
   age >= 14.765 days.
3. On each trading day, if the decision date's age is in the waxing window,
   target weight is +1.0 in VNQ; otherwise target weight is 0 (cash).
4. Trades execute at the next session's close via the engine. Expected to be
   out of the market about half of the time. Never short.

Implementation notes
* The phase is computed with plain arithmetic from ctx.date, taken at 00:00
  UTC. If the timestamp carries a time zone it is converted to UTC first; the
  time of day is dropped.
* Python's modulo returns a non-negative age, including for dates before the
  reference new moon.
* The strategy returns the target weight on every session. A position of 1.0
  in a single asset stays at 1.0 as the price moves, so repeating the target
  causes no trades between phase changes.
* Prices are not used. lookback is kept small.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

REFERENCE_NEW_MOON = pd.Timestamp("2000-01-06 18:14:00")  # UTC, tz-naive
SYNODIC_MONTH = 29.530588853
WAXING_CUTOFF = 14.765
LONG_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["VNQ"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        date = pd.Timestamp(ctx.date)
        if date.tz is not None:
            date = date.tz_convert("UTC").tz_localize(None)
        date = date.normalize()
        days = (date - REFERENCE_NEW_MOON) / pd.Timedelta(days=1)
        age = float(days) % SYNODIC_MONTH
        return {"VNQ": LONG_WEIGHT if age < WAXING_CUTOFF else 0.0}
