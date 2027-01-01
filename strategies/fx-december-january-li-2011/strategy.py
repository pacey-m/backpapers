"""December-January seasonality in currencies against the US dollar.

Paper: Li, B., Liu, B., Bianchi, R. J. and Su, J.-J. (2011), "Monthly
seasonality in currency returns: 1972-2010", JASSA - The Finsia Journal of
Applied Finance, Issue 3, 6-11. http://hdl.handle.net/10072/42725

Rules (meta.json "rules"):
1. Trade five currencies against the US dollar: the Australian dollar, euro,
   Swiss franc, Swedish krona and British pound. Each gets an equal 20% of NAV
   in notional exposure (our choice of equal weights), for a gross exposure of
   100% when invested.
2. Positions follow calendar months measured from the close of the last session
   of one month to the close of the last session of the next, a session being
   any weekday. Each change is decided one session before a month ends, so that
   it fills at the month-end close. In practice, on every day take the month of
   the second weekday after the decision date as the target month, and send new
   weights only when the target position differs from the current one.
3. When the target month is December, be long each foreign currency and short
   the US dollar: AUD_USD +0.2, EUR_USD +0.2, GBP_USD +0.2, USD_CHF -0.2,
   USD_SEK -0.2.
4. When the target month is January, reverse every position to be short each
   foreign currency and long the US dollar: AUD_USD -0.2, EUR_USD -0.2,
   GBP_USD -0.2, USD_CHF +0.2, USD_SEK +0.2.
5. When the target month is February to November, hold no positions, so the
   strategy is out of the market about ten months a year. There is no other
   signal, filter or stop.

Implementation notes
* The second weekday after the decision date uses Monday-to-Friday business-day
  arithmetic with no holiday calendar. It depends on the calendar only.
* "The target position differs from the current one" is read as a difference in
  which pairs are held or in their direction (long or short). Weights that have
  merely drifted are not traded, so there is no rebalancing within a month.
* The rules use no prices, so lookback only needs to be small.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SLICE = 0.20
DECEMBER = 12
JANUARY = 1
LEAD_WEEKDAYS = 2

# Direction of each pair when long the foreign currency against the US dollar.
# USD is the base currency of USD_CHF and USD_SEK, so their sign is negative.
LONG_FOREIGN = {
    "AUD_USD": 1.0,
    "EUR_USD": 1.0,
    "GBP_USD": 1.0,
    "USD_CHF": -1.0,
    "USD_SEK": -1.0,
}


class Strategy(BaseStrategy):
    universe = ["AUD_USD", "EUR_USD", "GBP_USD", "USD_CHF", "USD_SEK"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        target_month = (ctx.date + pd.offsets.BDay(LEAD_WEEKDAYS)).month

        if target_month == DECEMBER:
            side = 1.0
        elif target_month == JANUARY:
            side = -1.0
        else:
            side = 0.0

        target = {t: side * LONG_FOREIGN[t] * SLICE for t in self.universe} if side else {}

        target_signs = {t: w > 0.0 for t, w in target.items()}
        current_signs = {t: w > 0.0 for t, w in ctx.holdings.items() if w != 0.0}
        if target_signs == current_signs:
            return None
        return target
