"""Wednesday-to-Friday long in US equity index futures.

Paper: Thushara, S.C. and Perera, P. (2014), "Day of the Week Effect of Stock
Returns: Empirical Evidence from Colombo Stock Exchange", Kelaniya Journal of
Management 1(2), 16-27. doi:10.4038/kjm.v1i2.6451

Rules (meta.json "rules"):
1. Universe: ES=F, NQ=F, YM=F, RTY=F, each with weight 0.25 when long (total
   gross exposure 1.0).
2. Rebalance daily. On each decision date (the close of a session), look at the
   weekday of that session.
3. If the decision date is a Monday, Tuesday or Wednesday, the target weight is
   +0.25 for each of the four futures. Because trades fill at the next session's
   close, this means entering at Tuesday's close and holding through Friday's
   close.
4. If the decision date is a Thursday or Friday, the target weight is 0 for all
   four futures. The Thursday decision fills at Friday's close and exits the
   position there.
5. Holiday weeks: use the weekday of the actual session date. If Monday is a
   holiday, the Tuesday decision opens the long and it is held until the
   Thursday decision. If Friday is a holiday, the Wednesday decision still fills
   Thursday and the Thursday decision flattens at the next session.
6. No shorting, no leverage beyond 1.0 gross, and no signal other than the
   weekday.

Implementation notes
* The weekday is ctx.date.day_of_week (0 = Monday, ..., 4 = Friday).
* On a Monday/Tuesday/Wednesday decision, a future not yet held is bought at
  0.25; one already held is kept as it is (None), so the weekly position is
  opened at 0.25 each and drifts with prices until the exit instead of being
  re-balanced to 0.25 every day (which would only add trading costs). Any
  future not held still gets 0.25, so the four slices are always present.
* On a Thursday/Friday decision every future gets 0 (flat; no cost if already
  flat).
* Prices are not used for the signal; lookback is kept small.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SLICE = 0.25
LONG_WEEKDAYS = (0, 1, 2)  # Monday, Tuesday, Wednesday


class Strategy(BaseStrategy):
    universe = ["ES=F", "NQ=F", "YM=F", "RTY=F"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None]:
        weekday = int(ctx.date.day_of_week)
        if weekday in LONG_WEEKDAYS:
            return {
                t: (None if ctx.holdings.get(t, 0.0) > 0.0 else SLICE)
                for t in self.universe
            }
        return {t: 0.0 for t in self.universe}
