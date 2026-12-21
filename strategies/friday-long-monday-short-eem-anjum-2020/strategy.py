"""Friday-long, Monday-short weekday pattern on an emerging markets ETF.

Paper: Anjum, S. (2020), "Impact of market anomalies on stock exchange: a
comparative study of KSE and PSX", Future Business Journal 6(1), 1.
doi:10.1186/s43093-019-0006-4

Rules (meta.json "rules"):
1. Instrument: EEM, daily adjusted closes. Rebalance daily; each decision is
   made at a session close and fills at the next session's close.
2. Target position is held across two close-to-close return days only:
   Friday's (Thursday close to Friday close) and Monday's (Friday close to
   Monday close).
3. Decision on a Wednesday close: target weight +1.0 in EEM (fills at Thursday
   close, so the position earns Friday's return).
4. Decision on a Thursday close: target weight -1.0 in EEM (fills at Friday
   close, so the position earns Monday's return).
5. Decision on Monday, Tuesday and Friday closes: target weight 0.
6. Holidays: use the weekday of the decision date as above and ignore holiday
   shifts; if a session is missing, the engine's next available close is used.
7. Expected time out of the market: about 60% of sessions.

Implementation notes
* The weight depends only on the weekday of the decision date ctx.date
  (DatetimeIndex convention: Monday = 0, ..., Friday = 4). Prices are not used.
* The target is returned on every session. A day whose target equals the
  current position (for example 0 when already flat) trades nothing.
* Holiday shifts are ignored, per rule 6: if Thursday is a holiday, the
  Wednesday long fills at Friday's close and the Friday decision then sets 0;
  no other adjustment is made.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "EEM"
WEDNESDAY = 2
THURSDAY = 3
LONG_WEIGHT = 1.0
SHORT_WEIGHT = -1.0


class Strategy(BaseStrategy):
    universe = ["EEM"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        weekday = int(ctx.date.day_of_week)
        if weekday == WEDNESDAY:
            return {TICKER: LONG_WEIGHT}
        if weekday == THURSDAY:
            return {TICKER: SHORT_WEIGHT}
        return {TICKER: 0.0}
