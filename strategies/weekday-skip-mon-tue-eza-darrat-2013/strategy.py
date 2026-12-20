"""Skip Monday and Tuesday: South Africa day-of-week effect.

Paper: Darrat, A. F. (2013), "Seasonal Anomalies: A Closer Look at the
Johannesburg Stock Exchange", Contemporary Management Research.
doi:10.7903/cmr.10629

Rules (meta.json "rules"):
1. Instrument: EZA only. Decisions are taken daily at the close; trades fill
   at the next session's close.
2. Goal: earn the Wednesday, Thursday and Friday close-to-close returns. This
   means being long from Tuesday's close to Friday's close, and flat from
   Friday's close to Tuesday's close.
3. On each decision date, check its weekday. If it is Monday, Tuesday or
   Wednesday, set the target weight in EZA to +1.0. If it is Thursday or
   Friday, set the target weight to 0 (cash).
4. The Monday decision fills at Tuesday's close and the Thursday decision fills
   at Friday's close, so the position is held through Wednesday, Thursday and
   Friday returns.
5. If a holiday removes a weekday, use the weekday of the actual decision
   session with the same mapping. No leverage and no shorts. Cash earns nothing.
6. Expected to be out of the market about 40% of the time.

Implementation notes
* The weekday comes from ctx.date (the decision session), so holidays are
  handled as rule 5 says: the actual decision session's weekday is mapped,
  with no adjustment for the missing day.
* The target is recomputed every day. Being fully invested in a single ETF,
  a 1.0 weight does not drift, so re-sending it costs nothing.
* No price history is needed; lookback is kept minimal.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "EZA"
LONG_WEIGHT = 1.0
LONG_WEEKDAYS = (0, 1, 2)  # Monday, Tuesday, Wednesday decision dates


class Strategy(BaseStrategy):
    universe = ["EZA"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        weekday = int(pd.Timestamp(ctx.date).day_of_week)
        return {TICKER: LONG_WEIGHT if weekday in LONG_WEEKDAYS else 0.0}
