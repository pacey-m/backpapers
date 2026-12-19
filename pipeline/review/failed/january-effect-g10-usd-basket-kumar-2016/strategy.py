"""January effect in G10 currencies against the dollar.

Paper: Kumar, S. and Pathak, R. (2016), "Do the calendar anomalies still exist?
Evidence from Indian currency market", Managerial Finance.
doi:10.1108/mf-05-2015-0146

Rules (meta.json "rules"):
1. Universe: EUR_USD, GBP_USD and USD_JPY, rebalanced on the last session of
   each month.
2. On the last session of December, set weights to +1/3 EUR_USD, +1/3 GBP_USD
   and -1/3 USD_JPY. This is long EUR, GBP and JPY against USD, with gross
   exposure 1.
3. Hold those weights through the month-end decisions that fall within
   January. On the last session of January, set all weights to 0.
4. On all other month-end decisions, hold weight 0 in every pair. In short:
   the position is held from the December month-end decision (executed at the
   next close) to the January month-end decision (executed at the next close),
   and the strategy is flat for about 11 months a year.
5. The strategy is flat about 11/12 of the time. No leverage and no other
   signals.

Implementation notes
* The decision depends only on the calendar month of the decision date: a
  decision in December returns the long basket; any other month returns all
  zeros. With monthly rebalancing the only December decision is its last
  session, so this matches rule 2.
* The engine's one forced initial decision (two sessions before 2018-01-01)
  falls in late December 2017 and is not a month-end. Reading the month alone,
  it enters the basket there, a session or so before the December month-end,
  so January 2018 is not missed. This is the only deviation from rule 2.
* Prices are not used for the signal; carry (rollover) is credited or charged
  by the engine while the position is open. The method does constant work
  (no loops over the price history), and lookback is a modest 22 weekdays.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

ENTRY_MONTH = 12
LEG = 1.0 / 3.0
LONG_BASKET = {"EUR_USD": LEG, "GBP_USD": LEG, "USD_JPY": -LEG}
FLAT = {"EUR_USD": 0.0, "GBP_USD": 0.0, "USD_JPY": 0.0}


class Strategy(BaseStrategy):
    universe = ["EUR_USD", "GBP_USD", "USD_JPY"]
    rebalance = "M"
    lookback = 22

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month = int(pd.Timestamp(ctx.date).month)
        if month == ENTRY_MONTH:
            return dict(LONG_BASKET)
        return dict(FLAT)
