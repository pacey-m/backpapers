"""Short the weak weekdays in Bitcoin and Stacks.

Paper: Ergün, Z. C. (2024), "Calendar Anomalies in NFT Coins", Ekonomi Politika
ve Finans Arastirmalari Dergisi 9(1), 43-60. doi:10.30784/epfad.1393529
The paper measures the weekday pattern; the trading rule is ours.

Rules (meta.json "rules"):
1. Use daily closing USD prices of Bitcoin (BTC-USD) and Stacks (STX4847-USD) on
   the crypto calendar. The return of a weekday is that UTC day's close relative
   to the previous day's close.
2. Bitcoin: be short over the Thursday return and the Friday return, that is from
   Wednesday's close to Friday's close. Hold no Bitcoin position over any other
   day.
3. Stacks: be short over the Wednesday return, that is from Tuesday's close to
   Wednesday's close. Hold no Stacks position over any other day.
4. Because a target set on date d is filled at the close of d+1 and earns the
   return of d+2, set the Stacks short when d is a Monday and the Bitcoin short
   when d is a Tuesday or Wednesday. On every other decision date the target is
   zero (our choice of timing, so that the positions cover exactly the measured
   days).
5. Each coin has its own slice of 50% of NAV (our choice): an active short has
   weight -0.5 and an inactive coin has weight 0, with the rest in cash.
   Decentraland and Tezos are not traded because the paper finds no weekday
   effect for them. No filter, stop or volatility scaling is applied, and at
   least one position is open on only three of seven days.

Implementation notes
* The weekday is that of the decision date (Monday = 0).
* The full target for both coins is returned on every call, zeros included, so
  shorts are closed on time. On the Wednesday decision the open Bitcoin short is
  therefore reset to -0.5 of NAV.
* A coin with no valid price on the decision date gets weight 0.
* Only the current close is needed, so lookback = 1.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SHORT_WEIGHT = -0.5
# Decision weekdays (Monday = 0) on which each coin's target is short.
SHORT_DECISION_DAYS = {
    "BTC-USD": (1, 2),      # held over Thursday and Friday
    "STX4847-USD": (0,),    # held over Wednesday
}


class Strategy(BaseStrategy):
    universe = ["BTC-USD", "STX4847-USD"]
    rebalance = "D"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        weekday = ctx.date.day_of_week
        close = prices.iloc[-1]
        target: dict[str, float] = {}
        for ticker in self.universe:
            active = weekday in SHORT_DECISION_DAYS[ticker] and bool(np.isfinite(close[ticker]))
            target[ticker] = SHORT_WEIGHT if active else 0.0
        return target
