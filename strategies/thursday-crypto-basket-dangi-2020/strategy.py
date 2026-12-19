"""Thursday effect in altcoin returns (long-only Thursday basket).

Paper: Dangi, V. (2020), "Day of the Week Effect in Cryptocurrencies' Returns
and Volatility", Ramanujan International Journal of Business and Research 5(1),
139-167. doi:10.51245/rijbr.v5i1.2020.221

Rules (meta.json "rules"):
1. Universe: ETH-USD, LTC-USD, XRP-USD, BCH-USD, EOS-USD, each with weight 0.2
   when invested (gross 1.0). Daily rebalance on the crypto calendar (every UTC
   day is a session).
2. The goal is to hold the basket during the UTC Thursday, i.e. from the
   Wednesday 24:00 UTC close to the Thursday 24:00 UTC close.
3. Because orders fill at the next session's close, the decision made on the
   Tuesday session returns target weights of 0.2 per coin, so the position is
   entered at the Wednesday close.
4. On the Wednesday decision the target is all zeros, so the position is exited
   at the Thursday close.
5. On all other decision days (Thursday, Friday, Saturday, Sunday, Monday) the
   target is all zeros, and the position is flat.
6. The strategy is therefore invested about 1 day in 7 and in cash otherwise.
   No shorts and no leverage. Cash earns nothing.

Implementation notes
* The weekday is read from the decision date ctx.date, which on the crypto
  calendar is a UTC calendar day (day_of_week: Monday = 0, so Tuesday = 1).
* The target is returned explicitly every day (0.2 each on Tuesday, zeros
  otherwise). While flat, a zero target trades nothing and costs nothing.
* The signal needs no price history; lookback is kept small so the backtest
  starts as soon as all five coins have data.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

COIN_WEIGHT = 0.2
DECISION_WEEKDAY = 1  # Tuesday (Monday = 0); fills at the Wednesday close


class Strategy(BaseStrategy):
    universe = ["ETH-USD", "LTC-USD", "XRP-USD", "BCH-USD", "EOS-USD"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        invest = int(ctx.date.day_of_week) == DECISION_WEEKDAY
        w = COIN_WEIGHT if invest else 0.0
        return {t: float(w) for t in self.universe}
