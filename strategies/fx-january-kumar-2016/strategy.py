"""January effect in currencies, with AUD as the home currency.

Paper: Kumar, S. and Pathak, R. (2016), "Do the calendar anomalies still exist?
Evidence from Indian currency market", Managerial Finance.
doi:10.1108/mf-05-2015-0146

Rules (meta.json "rules"):
1. Trade four currency pairs: AUD_USD, EUR_AUD, GBP_AUD and AUD_JPY. The target
   is a basket that is long or short USD, EUR, GBP and JPY against AUD, with 25%
   of NAV in notional exposure per pair (gross exposure 100%).
2. Decide on the last session of each month. No price history or other signal is
   used, only the calendar month of the decision date.
3. If the decision date is in December (so the coming holding month is January),
   go long the four foreign currencies against AUD: AUD_USD = -0.25,
   EUR_AUD = +0.25, GBP_AUD = +0.25, AUD_JPY = -0.25.
4. If the decision date is in any other month, go short the four foreign
   currencies against AUD: AUD_USD = +0.25, EUR_AUD = -0.25, GBP_AUD = -0.25,
   AUD_JPY = +0.25.
5. Reset the weights to these targets at every monthly decision. Trades execute
   at the next session's close, so the long position runs from the close of the
   first session of January to the close of the first session of February.

Implementation notes
* AUD is the base currency in AUD_USD and AUD_JPY, so being long the foreign
  currency there is a negative weight. In EUR_AUD and GBP_AUD it is positive.
* Only ctx.date.month is used, so lookback is 1 and prices are never read.
* The engine's forced initial decision is not a month-end. It is treated by the
  calendar month of its date, like any other decision (late December 2017 gives
  the January 2018 long basket).
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL_MONTH = 12  # a December decision sets up the January holding month
SLICE = 0.25

# Weights that are long USD, EUR, GBP and JPY against AUD.
LONG_FOREIGN = {
    "AUD_USD": -SLICE,
    "EUR_AUD": SLICE,
    "GBP_AUD": SLICE,
    "AUD_JPY": -SLICE,
}


class Strategy(BaseStrategy):
    universe = ["AUD_USD", "EUR_AUD", "GBP_AUD", "AUD_JPY"]
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        direction = 1.0 if ctx.date.month == SIGNAL_MONTH else -1.0
        return {pair: direction * weight for pair, weight in LONG_FOREIGN.items()}
