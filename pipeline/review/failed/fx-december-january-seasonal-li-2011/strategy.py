"""G10 currency December strength / January reversal.

Paper: Li, B., Liu, B., Bianchi, R. J. and Su, J.-J. (2011), "Monthly seasonality
in currency returns: 1972-2010", Griffith Research Online.
http://hdl.handle.net/10072/42725

Rules (meta.json "rules"):
1. Universe: EUR_USD, GBP_USD, AUD_USD, NZD_USD, USD_JPY, USD_CHF, USD_CAD. Each
   is a foreign currency against USD; 'long the foreign currency' means long
   EUR_USD, GBP_USD, AUD_USD, NZD_USD, but short USD_JPY, USD_CHF, USD_CAD.
2. Decide on the last weekday session of each month (rebalance M). The weights
   apply for the following calendar month.
3. If the next month is December, go long the foreign currency in each of the 7
   pairs with a weight of 1/7 each, signed by the pair convention (positive for
   EUR_USD, GBP_USD, AUD_USD, NZD_USD; negative for USD_JPY, USD_CHF, USD_CAD).
   Gross exposure is 1.
4. If the next month is January, take the opposite positions (short the foreign
   currency against USD) with the same 1/7 sizing.
5. In all other months hold no position (all weights 0).
6. Positions earn or pay the rollover as modelled by the engine; no other filters.

Implementation notes
* On a month-end decision the "next month" is the calendar month after
  ctx.date's month: the last session of November sets December weights, the last
  session of December sets January weights, the last session of January goes flat.
* The engine's one forced initial decision is not a month-end. Its weights only
  hold until the next month-end decision, i.e. during the rest of ctx.date's own
  month, so there the month that the weights apply to is taken as the current
  month (simplest reading).
* The signal uses the calendar only; prices are never read, so each call is a
  constant-time lookup with no pandas work. The weight table is precomputed as
  module-level constants (read only, no state kept between calls).
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

WEIGHT = 1.0 / 7.0
UNIVERSE = ["EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD", "USD_JPY", "USD_CHF", "USD_CAD"]
# Sign of the pair weight that is long the foreign currency against USD.
LONG_FOREIGN_SIGN = {
    "EUR_USD": 1.0,
    "GBP_USD": 1.0,
    "AUD_USD": 1.0,
    "NZD_USD": 1.0,
    "USD_JPY": -1.0,
    "USD_CHF": -1.0,
    "USD_CAD": -1.0,
}


class Strategy(BaseStrategy):
    universe = ["EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD", "USD_JPY", "USD_CHF", "USD_CAD"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month = int(ctx.date.month)
        target_month = (month % 12) + 1 if ctx.is_month_end else month

        if target_month == 12:
            direction = 1.0    # long foreign currencies against USD
        elif target_month == 1:
            direction = -1.0   # short foreign currencies against USD
        else:
            direction = 0.0

        return {t: float(direction * LONG_FOREIGN_SIGN[t] * WEIGHT) for t in UNIVERSE}
