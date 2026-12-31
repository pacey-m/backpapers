"""Day-of-the-week effect in Polish equities (EPOL).

Paper: Guidi, F., Gupta, R. and Maheshwari, S. (2011), "Weak-form Market
Efficiency and Calendar Anomalies for Eastern Europe Equity Markets", Journal of
Emerging Market Finance. doi:10.1177/097265271101000304

Rules (meta.json "rules"):
1. Trade a single instrument, EPOL, standing for the Polish WIG index, either
   100% long or fully in cash (long-or-cash form is our choice). Review it every
   session.
2. Hold EPOL for the close-to-close returns of Mondays, Thursdays and Fridays,
   the weekdays with significant positive Polish returns in the full-sample
   GARCH-M estimates. The days are fixed and never re-estimated.
3. Be in cash for the Tuesday and Wednesday returns (our choice: no short
   position, because these days show no significant effect). The strategy is
   therefore out of the market about 40% of the time.
4. Orders fill at the next session's close, so decide from the weekday of the
   decision date: on a Tuesday, Wednesday or Thursday set the EPOL weight to 1.0;
   on a Monday or Friday set it to 0. In a normal week this buys at Wednesday's
   close and sells at Monday's close (timing is our choice).
5. Use no other filter, stop, trend rule or volatility scaling.

Implementation notes
* The weekday is that of the decision date (ctx.date, the last row of prices).
  Holidays are not predicted, so in holiday weeks the days held can shift.
* The target is returned on every session. The engine only needs to trade when
  it changes.
* The forced initial decision follows the same weekday rule.
* No price history is used by the signal, so lookback is kept minimal.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "EPOL"
# Decision weekdays on which the target is long (Monday = 0): Tue, Wed, Thu.
LONG_DECISION_DAYS = (1, 2, 3)


class Strategy(BaseStrategy):
    universe = ["EPOL"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        is_long = ctx.date.day_of_week in LONG_DECISION_DAYS
        return {TICKER: 1.0 if is_long else 0.0}
