"""Intra-quarter month seasonality in European equities (VGK).

Paper: Alves, C. F. F. (2014), "Evidence for the seasonality of European equity
fund performance", Applied Economics Letters. doi:10.1080/13504851.2014.914137

Rules (meta.json "rules"):
1. Decide at the last session of each month for the following calendar month.
2. If the following month is January, April, July or October (first month of a
   quarter), set the VGK weight to 0 (cash, no interest).
3. If the following month is any other month (February, March, May, June,
   August, September, November, December), set the VGK weight to 1.0.
4. Expected to be out of the market about one third of the time.
5. No shorting and no leverage.

Implementation notes
* The "following month" is always the calendar month after the decision date's
  month. This also covers the engine's one forced initial decision, two sessions
  before OOS_START, which is not a month-end. That decision falls in late
  December, so the following month is January and the strategy starts in cash.
* The rule uses only the calendar, so no price is read. lookback is kept small.
* Orders execute at the close of the next session, which is the first session of
  the following month. Each holding therefore runs from the first session's close
  of the month to the first session's close of the next month. This lag comes from
  the engine's execution model; it is not a change to the rules.
* The full weight of 1.0 is sent at every month-end in months 2 and 3 of the
  quarter. This tops the position back up to 100% of NAV, as rule 3 states.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

QUARTER_FIRST_MONTHS = {1, 4, 7, 10}
INVESTED_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["VGK"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        next_month = ctx.date.month % 12 + 1
        if next_month in QUARTER_FIRST_MONTHS:
            return {"VGK": 0.0}
        return {"VGK": INVESTED_WEIGHT}
