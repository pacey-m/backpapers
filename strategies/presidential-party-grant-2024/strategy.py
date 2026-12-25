"""Presidential party stock-bond switching.

Paper: Grant, J. L. and Trahan, E. A. (2024), "Presidential Elections and Asset
Returns: An Update and Extension for Active Investors", The Journal of Wealth
Management. doi:10.3905/jwm.2024.1.248

Rules (meta.json "rules"):
1. At the last session of each month, determine the party of the US President in
   office on that date, using inauguration dates (20 January) as the changeover.
2. Fixed table: before 2017-01-20 Democrat; from 2017-01-20 Republican; from
   2021-01-20 Democrat; from 2025-01-20 Republican (term running to 2029-01-20).
3. If the President is a Democrat, set SPY to 100% and IEF to 0%.
4. If the President is a Republican, set IEF to 100% and SPY to 0%.
5. Rebalance to these weights every month. No leverage and no short positions.
6. The strategy is out of the stock market during every Republican term, roughly
   half of the time over the long run.

Implementation notes
* The decision date is ctx.date. A date on or after a changeover date belongs to
  the new President.
* The table is followed as written: every date before 2017-01-20 counts as
  Democrat, although this is not historically true for all earlier years.
* The winner of the term starting 2029-01-20 is unknown. Until the table is
  updated, the last entry (Republican) keeps applying.
* Target weights are returned on every call, including the engine's forced
  first decision, which need not be a month-end.
* No signal is computed from prices, so lookback is 1.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

DEMOCRAT = "D"
REPUBLICAN = "R"
PARTY_BEFORE_TABLE = DEMOCRAT
# (first day in office, party), in date order.
# Update this table after the 2028 election (new term from 2029-01-20).
CHANGEOVERS = (
    ("2017-01-20", REPUBLICAN),
    ("2021-01-20", DEMOCRAT),
    ("2025-01-20", REPUBLICAN),
)


class Strategy(BaseStrategy):
    universe = ["SPY", "IEF"]
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        party = PARTY_BEFORE_TABLE
        for start, incoming in CHANGEOVERS:
            if ctx.date >= pd.Timestamp(start):
                party = incoming
        if party == DEMOCRAT:
            return {"SPY": 1.0, "IEF": 0.0}
        return {"SPY": 0.0, "IEF": 1.0}
