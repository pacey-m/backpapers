"""Greek equity winter-months calendar rule.

Paper: Basdekidou, V. (2016), "Personalized Temporal Trading Functionalities
Engaged in Calendar Market Anomalies: Empirical Evidences from the 2007 and
2009 Financial Crises", Journal of Business & Financial Affairs.
doi:10.4172/2167-0234.1000225

Rules (meta.json "rules"):
1. Decide on the last session of each month; the trade executes at the next
   session's close.
2. If the next calendar month is November, December, January, February, March
   or April, hold GREK with weight +1.0.
3. If the next calendar month is May to October, hold no position (all cash,
   no interest).
4. The strategy is expected to be out of the market about 50% of the time. It
   never shorts and uses no leverage.

Implementation notes
* "Next calendar month" is the month after the decision date's month, so a
  December decision maps to January.
* The engine makes one forced initial decision two sessions before OOS_START,
  which is not a month-end. On such a date the position applies to the rest of
  the current month as well, so the current month is used in place of the next
  one. This is an assumption, and it does not change the result here: that
  decision falls in late December, and December and January are both
  holding months.
* Prices are not needed for the signal. lookback is kept small.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "GREK"
HOLD_MONTHS = {11, 12, 1, 2, 3, 4}
WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month = int(ctx.date.month)
        if ctx.is_month_end:
            month = month % 12 + 1  # next calendar month (December -> January)
        return {TICKER: WEIGHT if month in HOLD_MONTHS else 0.0}
