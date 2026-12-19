"""Bitcoin November seasonal long.

Paper: Fraz, A., Hassan, A. and Chughtai, S. (2019), "Seasonality in Bitcoin
Market", NICE Research Journal. doi:10.51239/nrjss.v0i0.78

Rules (meta.json "rules"):
1. Use BTC-USD on the 24/7 crypto calendar; every UTC calendar day is a session
   that closes at 24:00 UTC.
2. Decide daily. On the last session of October (October 31 close), set the
   BTC-USD weight to +1.0, which fills at the next session's close.
3. Hold the +1.0 weight through November, returning no change on days in
   between.
4. On the last session of November (November 30 close), set the weight to 0 and
   stay in cash until the next October month-end.
5. In every month other than November the weight is 0 (cash, earning nothing).
   No shorts and no leverage.
6. Expected time in the market is about 30 of 365 days (roughly 8%).

Implementation notes
* The decision date's month and ``ctx.is_month_end`` (on the crypto calendar the
  last calendar day of the month) identify October 31 and November 30.
* November days other than the 30th return ``None`` (no change), as rule 3
  says. If the strategy is flat in November (no prior October 31 entry), it
  stays flat, matching "flat before the first October 31".
* All other days return a weight of 0, which trades nothing when already flat.
* Only the decision date is used, so the lookback is minimal.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "BTC-USD"
ENTRY_MONTH = 10
HOLD_MONTH = 11
LONG_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["BTC-USD"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        month = ctx.date.month
        if month == ENTRY_MONTH and ctx.is_month_end:
            return {TICKER: LONG_WEIGHT}
        if month == HOLD_MONTH:
            if ctx.is_month_end:
                return {TICKER: 0.0}
            return None
        return {TICKER: 0.0}
