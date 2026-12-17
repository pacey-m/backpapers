"""St. Patrick's Day effect in Bitcoin and Ether.

Paper: Bai, M., Qin, Y., Spence, E. and Guo, Z. (2026), "Is There a 'Luck of
the Irish' Sentiment Effect?", Accounting and Finance. doi:10.1111/acfi.70313
(The paper studies stock indices; applying the effect to crypto is our own
extension.)

Rules (meta.json "rules"):
1. Universe: BTC-USD and ETH-USD, on the 24/7 crypto calendar where each UTC
   day closes at 24:00 UTC.
2. The goal is to hold both coins across the March 17 UTC day, that is, from
   the March 16 close to the March 17 close, and to be flat otherwise.
3. Because orders fill at the close of the session after the decision, the
   strategy decides on March 15 and returns weights of 0.5 for BTC-USD and 0.5
   for ETH-USD. This fills at the March 16 close.
4. On every other date, including March 16, the strategy returns weights of 0
   for both coins. The March 16 decision therefore fills at the March 17 close
   and closes the position.
5. No shorting and no leverage: gross exposure is 1.0 during the holding day
   and 0 otherwise. Cash earns nothing.
6. Expected time in the market is about 1 day per year per coin.

Implementation notes
* The decision is driven purely by the calendar date ``ctx.date`` (a UTC day on
  the crypto calendar); prices are not used. Explicit zeros are returned on
  every date other than March 15, as the rules state; re-sending a zero target
  while already flat trades nothing.
* lookback is minimal (2 days) because no price history is needed.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

ENTRY_MONTH = 3
ENTRY_DAY = 15
WEIGHT = 0.5


class Strategy(BaseStrategy):
    universe = ["BTC-USD", "ETH-USD"]
    rebalance = "D"
    lookback = 2

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        date = pd.Timestamp(ctx.date)
        w = WEIGHT if (date.month == ENTRY_MONTH and date.day == ENTRY_DAY) else 0.0
        return {t: float(w) for t in self.universe}
