"""Currency December strength and January reversal.

Paper: Li, B., Liu, B., Bianchi, R. J. and Su, J.-J. (2011), "Monthly seasonality
in currency returns: 1972-2010", Griffith Research Online.
http://hdl.handle.net/10072/42725

Rules (meta.json "rules"):
1. Trade eight currencies against the US dollar, each with an absolute weight of
   12.5% of NAV (gross exposure 100%).
2. On every weekday session t, find the second weekday after t (Monday to
   Friday, counting forward from t). Its calendar month sets the target, because
   an order decided on t fills at the next session's close and first earns the
   return of the session after that.
3. If that month is December, be long the foreign currencies: +0.125 in EUR_USD,
   GBP_USD, AUD_USD and NZD_USD, and -0.125 in USD_JPY, USD_CHF, USD_CAD and
   USD_SEK.
4. If that month is January, be short the foreign currencies: -0.125 in EUR_USD,
   GBP_USD, AUD_USD and NZD_USD, and +0.125 in USD_JPY, USD_CHF, USD_CAD and
   USD_SEK.
5. In any other month, hold no positions (all weights zero).
6. Trade only when the target state (long, short or flat) changes; otherwise
   return no change. As a result the December position runs from the last close
   of November to the last close of December, the January position from there to
   the last close of January, and the strategy is out of the market about ten
   months a year.

Implementation notes
* The second weekday after t comes from calendar arithmetic (business-day
  offset, Monday to Friday). Holidays are ignored.
* The current state (long, short or flat the foreign currencies) is read from the
  signs of the positions held, taken over all held pairs, so it does not depend
  on any single pair having a price.
* On the first call a non-flat target is opened, since nothing is held yet.
* A pair with no price on the decision date gets weight 0 when a trade is made;
  its 12.5% is not redistributed.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

PAIR_WEIGHT = 0.125
# Sign of the position that is long the foreign currency against the dollar.
FOREIGN_LONG_SIGN = {
    "EUR_USD": 1.0,
    "GBP_USD": 1.0,
    "AUD_USD": 1.0,
    "NZD_USD": 1.0,
    "USD_JPY": -1.0,
    "USD_CHF": -1.0,
    "USD_CAD": -1.0,
    "USD_SEK": -1.0,
}
WEEKDAYS_AHEAD = 2
# Target state by calendar month: +1 long foreign currencies, -1 short; else flat.
MONTH_STATE = {12: 1, 1: -1}


class Strategy(BaseStrategy):
    universe = list(FOREIGN_LONG_SIGN)
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        effective = ctx.date + pd.offsets.BDay(WEEKDAYS_AHEAD)
        target = MONTH_STATE.get(effective.month, 0)

        exposure = sum(
            sign * ctx.holdings.get(pair, 0.0) for pair, sign in FOREIGN_LONG_SIGN.items()
        )
        current = int(np.sign(exposure))
        if target == current:
            return None

        latest = prices.iloc[-1]
        return {
            pair: (target * sign * PAIR_WEIGHT if target != 0 and pd.notna(latest[pair]) else 0.0)
            for pair, sign in FOREIGN_LONG_SIGN.items()
        }
