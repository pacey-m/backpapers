"""September seasonality in the euro, Swiss franc and Swedish krona.

Paper: Li, B., Liu, B., Bianchi, R. J. and Su, J.-J. (2011), "Monthly seasonality
in currency returns: 1972-2010", JASSA - The Finsia Journal of Applied Finance.
http://hdl.handle.net/10072/42725

Rules (meta.json "rules"):
1. Trade only the three currencies whose September return the paper finds
   significantly higher than their average return in the other months: the euro,
   the Swiss franc and the Swedish krona. The list is fixed.
2. When invested, be long each of the three foreign currencies against the US
   dollar with one third of NAV each (our choice of equal weights and gross
   exposure of 1): EUR_USD +1/3, USD_CHF -1/3, USD_SEK -1/3.
3. Hold the position over the calendar month of September, from the close of the
   last weekday of August to the close of the last weekday of September. Orders
   fill at the next session's close, so on each decision date find the second
   weekday after it: if that day is in September the target is invested, otherwise
   it is flat. Set the weights once on entry and leave them unchanged until the
   exit.
4. In all other months hold no position (our choice), so the strategy is out of
   the market about eleven months of the year.

Implementation notes
* "Second weekday after" is the decision date plus two business days (Monday to
  Friday, no holiday adjustment), matching the forex calendar.
* While invested with all three positions open, the strategy returns None, so the
  weights drift over the month. While flat with nothing held, it also returns None.
* The signal depends only on the calendar, so prices are not used.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

INVESTED_MONTH = 9
FILL_AHEAD_WEEKDAYS = 2
TARGET = {"EUR_USD": 1.0 / 3.0, "USD_CHF": -1.0 / 3.0, "USD_SEK": -1.0 / 3.0}


class Strategy(BaseStrategy):
    universe = ["EUR_USD", "USD_CHF", "USD_SEK"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        second_weekday = ctx.date + pd.offsets.BDay(FILL_AHEAD_WEEKDAYS)

        if second_weekday.month == INVESTED_MONTH:
            if all(pair in ctx.holdings for pair in self.universe):
                return None
            return dict(TARGET)

        if ctx.holdings:
            return {pair: 0.0 for pair in self.universe}
        return None
