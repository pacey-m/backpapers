"""G10 currency January short / April long seasonality.

Paper: Tse, Y. (2017), "Return seasonality in the foreign exchange market",
Applied Economics Letters. doi:10.1080/13504851.2017.1290766

Rules (meta.json "rules"):
1. Decisions are made on the last session of each month. Trades fill at the
   next session's close.
2. Define the foreign-currency direction of each pair: long EUR_USD, GBP_USD,
   AUD_USD, NZD_USD means long the foreign currency. Long USD_JPY, USD_CHF,
   USD_CAD, USD_NOK, USD_SEK means short the foreign currency. A 'long foreign
   basket' therefore has +w in the first four pairs and -w in the last five.
3. Each pair has weight magnitude w = 1/9, so gross exposure is 1.
4. At the last session of December, set the basket short foreign currencies:
   -w in EUR_USD, GBP_USD, AUD_USD and NZD_USD, and +w in USD_JPY, USD_CHF,
   USD_CAD, USD_NOK and USD_SEK. Hold it through the January month-end decision.
5. At the last session of March, set the basket long foreign currencies:
   +w in EUR_USD, GBP_USD, AUD_USD and NZD_USD, and -w in the five USD_xxx
   pairs. Hold it through the April month-end decision.
6. At all other month-end decisions (the January, April, and all other months'
   ends) set all weights to 0. The strategy is in the market about 2 months out
   of 12 and is flat otherwise.

Implementation notes
* The target is chosen from the calendar month of the decision date:
  December -> short-foreign basket, March -> long-foreign basket, any other
  month -> flat.
* The engine's one forced initial decision (two sessions before OOS_START) is
  not a month-end. The rules only act at month-ends, so on that date the
  strategy stays flat; the regular December month-end decision a few sessions
  later sets the January basket.
* No price data is needed; the universe is written as a plain list literal and
  the method does constant work.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

W = 1.0 / 9.0
FOREIGN_QUOTED = ("EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD")  # long pair = long foreign
USD_BASED = ("USD_JPY", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK")  # long pair = short foreign
SHORT_FOREIGN_MONTH = 12  # decided at December's end, held through January
LONG_FOREIGN_MONTH = 3    # decided at March's end, held through April


class Strategy(BaseStrategy):
    universe = [
        "EUR_USD",
        "GBP_USD",
        "AUD_USD",
        "NZD_USD",
        "USD_JPY",
        "USD_CHF",
        "USD_CAD",
        "USD_NOK",
        "USD_SEK",
    ]
    rebalance = "M"
    lookback = 20

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        direction = 0.0  # +1 = long foreign currencies, -1 = short foreign currencies
        if ctx.is_month_end:
            month = int(ctx.date.month)
            if month == SHORT_FOREIGN_MONTH:
                direction = -1.0
            elif month == LONG_FOREIGN_MONTH:
                direction = 1.0
        out: dict[str, float] = {}
        for t in FOREIGN_QUOTED:
            out[t] = float(direction * W) if direction != 0.0 else 0.0
        for t in USD_BASED:
            out[t] = float(-direction * W) if direction != 0.0 else 0.0
        return out
