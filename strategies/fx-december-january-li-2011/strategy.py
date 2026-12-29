"""December-January seasonality in major currencies.

Paper: Li, B., Liu, B., Bianchi, R. J. and Su, J.-J. (2011), "Monthly seasonality
in currency returns: 1972-2010", JASSA - The Finsia Journal of Applied Finance
2011(3), 6-11. http://hdl.handle.net/10072/42725

Rules (meta.json "rules"):
1. Trade five currencies against the US dollar: the Australian dollar, euro, Swiss
   franc, Swedish krona and British pound. These are the ones the paper finds to
   have a significantly higher December return than in other months.
2. Give each currency an equal notional of 20% of NAV, so gross exposure is 100%
   when invested (our choice).
3. December: hold all five foreign currencies long against the dollar, from the
   close of the last session of November to the close of the last session of
   December. The weights are AUD_USD +0.2, EUR_USD +0.2, GBP_USD +0.2,
   USD_CHF -0.2 and USD_SEK -0.2.
4. January: hold all five foreign currencies short against the dollar, from the
   close of the last session of December to the close of the last session of
   January. The weights are AUD_USD -0.2, EUR_USD -0.2, GBP_USD -0.2,
   USD_CHF +0.2 and USD_SEK +0.2.
5. From February to November hold no position (our choice: the paper's trade
   covers only December and January). The strategy is therefore out of the market
   about ten months a year.
6. Decide daily. On decision date t, find the second weekday after t; its calendar
   month sets the target (December long, January short, otherwise flat), so that
   the trade fills at the close of the next session. Send new weights only when
   this target differs from the target of the previous session; otherwise make no
   change.

Implementation notes
* Forex sessions are all weekdays (holidays included), so weekdays after t are
  counted with pandas BDay. Only the calendar is used, never future prices.
* The previous session's target is set by the second weekday after t-1, which is
  the first weekday after t.
* Initialisation: if the target is long or short and nothing is held (the engine's
  first decision can fall inside December or January), the target weights are sent
  even though the target has not changed.
* USD_CHF and USD_SEK have the foreign currency as the quote currency, so their
  signs are inverted.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

NOTIONAL = 0.2
# Sign of the pair weight that is long the foreign currency against the dollar.
FOREIGN_LONG_SIGN = {
    "AUD_USD": 1.0,
    "EUR_USD": 1.0,
    "GBP_USD": 1.0,
    "USD_CHF": -1.0,
    "USD_SEK": -1.0,
}
# Month of the second weekday after the decision date -> direction (else flat).
MONTH_DIRECTION = {12: 1, 1: -1}


class Strategy(BaseStrategy):
    universe = ["AUD_USD", "EUR_USD", "GBP_USD", "USD_CHF", "USD_SEK"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        next_day = ctx.date + pd.offsets.BDay(1)
        second_day = ctx.date + pd.offsets.BDay(2)
        target = MONTH_DIRECTION.get(second_day.month, 0)
        previous = MONTH_DIRECTION.get(next_day.month, 0)

        needs_entry = target != 0 and not ctx.holdings
        if target == previous and not needs_entry:
            return None
        if target == 0:
            return {pair: 0.0 for pair in self.universe}
        return {pair: target * FOREIGN_LONG_SIGN[pair] * NOTIONAL for pair in self.universe}
