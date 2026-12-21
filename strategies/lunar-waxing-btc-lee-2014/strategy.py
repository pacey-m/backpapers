"""Lunar waxing-half Bitcoin timing.

Paper: Lee, M-T., Lee, M-L., Chiu, B-H. and Lee, C-L. (2014), "Do lunar phases
affect US REIT returns?", Investment Analysts Journal.
doi:10.1080/10293523.2014.11082570

Rules (meta.json "rules"):
1. Lunar age is computed from the calendar alone. Use a reference new moon at
   2000-01-06 18:14 UTC and a synodic month of 29.530588853 days.
2. For a given date, age = ((datetime - reference) in days) mod 29.530588853.
   The phase is waxing if age < 14.765294 (new moon to full moon) and waning
   otherwise.
3. Evaluate the phase at 12:00 UTC of the calendar day whose return the
   position will earn. A decision on day t's close fills at day t+1's close,
   so the position earns day t+2's return. Use the age at 12:00 UTC of day t+2.
4. Each day, if that age is in the waxing half, set the BTC-USD weight to
   +1.0. Otherwise set it to 0 and hold cash.
5. There are no shorts and no leverage. Expect the strategy to be out of the
   market about half the time.

Implementation notes
* Crypto runs on the 24/7 calendar, so day t+2 is ctx.date plus two calendar
  days. The phase uses pure datetime arithmetic on ctx.date (treated as a UTC
  calendar day); prices are not used for the signal.
* When the target equals the current position (already long while waxing),
  the BTC-USD position is kept with None, so nothing is traded and no cost is
  paid. A single 100% position does not drift away from 100%, so this is the
  same portfolio as re-sending +1.0. Trades happen only at phase flips.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "BTC-USD"
REFERENCE_NEW_MOON = pd.Timestamp("2000-01-06 18:14:00")
SYNODIC_MONTH = 29.530588853
WAXING_LIMIT = 14.765294
DAYS_AHEAD = 2
EVAL_HOUR = 12
WEIGHT = 1.0


def lunar_age(when: pd.Timestamp) -> float:
    """Days since the last mean new moon at the (naive UTC) timestamp ``when``."""
    days = (when - REFERENCE_NEW_MOON).total_seconds() / 86400.0
    return days % SYNODIC_MONTH


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None]:
        day = pd.Timestamp(ctx.date)
        if day.tzinfo is not None:
            day = day.tz_convert("UTC").tz_localize(None)
        target_time = day.normalize() + pd.Timedelta(days=DAYS_AHEAD, hours=EVAL_HOUR)
        waxing = lunar_age(target_time) < WAXING_LIMIT

        held = ctx.holdings.get(TICKER, 0.0) > 0.0
        if waxing:
            return {TICKER: None} if held else {TICKER: WEIGHT}
        return {TICKER: 0.0}
