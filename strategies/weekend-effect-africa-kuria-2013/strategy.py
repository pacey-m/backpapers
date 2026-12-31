"""January-only African equities (AFK as proxy).

Paper: Kuria, A. M. and Riro, G. K. (2013), "Stock Market Anomalies: A Study of
Seasonal Effects on Average Returns of Nairobi Securities Exchange", Research
Journal of Finance and Accounting 4(7), 207-214.

Rules (meta.json "rules"):
1. Trade one instrument, AFK (our proxy), long only: its weight is 100% of NAV
   while the January position is on. The signal is the calendar month alone.
2. Hold AFK over the calendar month of January, from the close of the last
   session of December to the close of the last session of January (our choice
   of execution points). The function runs daily. For decision date d, let n be
   the next Monday-to-Friday date after d. Target weight is 1.0 if n is the last
   weekday of December, or if n falls in January and is not the last weekday of
   January. Orders fill at the next session's close.
3. On every other decision date the target weight is 0.0 and the capital stays in
   cash. The strategy is expected to be out of the market about 11 months of each
   year.

Implementation notes
* n comes from the decision date alone and ignores holidays, as rule 2 says.
* n is the last weekday of its month when the weekday after n is in another month.
* The target depends only on the date, so the first decision needs no special
  handling. When the target already matches the current position, the method
  returns None (no change), so nothing is traded.
* No price history is used, so lookback is 1.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "AFK"
WEIGHT = 1.0
JANUARY = 1
DECEMBER = 12


class Strategy(BaseStrategy):
    universe = ["AFK"]
    rebalance = "D"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        next_day = ctx.date + pd.offsets.BDay(1)
        day_after = next_day + pd.offsets.BDay(1)

        last_of_december = next_day.month == DECEMBER and day_after.month != DECEMBER
        inside_january = next_day.month == JANUARY and day_after.month == JANUARY
        invest = last_of_december or inside_january

        if invest == (TICKER in ctx.holdings):
            return None
        return {TICKER: WEIGHT if invest else 0.0}
