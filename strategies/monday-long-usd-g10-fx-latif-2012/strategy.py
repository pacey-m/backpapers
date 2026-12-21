"""Monday-only long-dollar G10 FX basket.

Paper: Latif, M., Arshad, S., Fatima, M. and Farooq, S. (2012), "Market
Efficiency, Market Anomalies, Causes, Evidences, and Some Behavioral Aspects
of Market Anomalies", Research Journal of Finance and Accounting. The paper
surveys equity calendar anomalies; the FX Monday rule here is our extension.

Rules (meta.json "rules"):
1. Universe: EUR_USD, GBP_USD, AUD_USD, USD_JPY, USD_CHF, USD_CAD. Rebalance daily.
2. Target weights are computed on each decision date. Trades fill at the next
   session's close.
3. On every Thursday decision date (or the last weekday before a Friday that is
   a holiday gap), set the long-USD basket: weight -1/6 on EUR_USD, GBP_USD and
   AUD_USD, and +1/6 on USD_JPY, USD_CHF and USD_CAD (gross exposure 1.0). It
   fills at Friday's close and is held through Monday's close.
4. On every Friday decision date, set all weights to 0. The exit fills at
   Monday's close, so the position earns the Friday-close to Monday-close return.
5. On Monday, Tuesday and Wednesday decision dates, all weights are 0 (flat).
   The position is therefore held only from Friday's close to Monday's close.
6. The strategy is flat about 80% of the time. No leverage beyond gross 1.0,
   and the rest of the capital is idle cash.

Implementation notes
* Forex runs on the 24/5 calendar: every weekday is a session, holidays
  included, so the session after a Thursday is always Friday and the session
  after a Friday is always Monday. The "holiday gap" case of rule 3 therefore
  never arises; the entry is simply the decision date whose weekday is Thursday.
* Every non-Thursday decision returns weight 0 for all pairs. When already
  flat this trades nothing, so it costs nothing.
* Weekend rollover (carry) is accrued by the engine.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LEG = 1.0 / 6.0
SHORT_PAIRS = ["EUR_USD", "GBP_USD", "AUD_USD"]  # USD is the quote: short = long USD
LONG_PAIRS = ["USD_JPY", "USD_CHF", "USD_CAD"]   # USD is the base: long = long USD
THURSDAY = 3


class Strategy(BaseStrategy):
    universe = ["EUR_USD", "GBP_USD", "AUD_USD", "USD_JPY", "USD_CHF", "USD_CAD"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if ctx.date.day_of_week == THURSDAY:
            w = {t: -LEG for t in SHORT_PAIRS}
            w.update({t: LEG for t in LONG_PAIRS})
            return w
        return {t: 0.0 for t in self.universe}
