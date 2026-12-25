"""Share repurchase drift: buyback firms (PKW) minus the market (SPY).

Paper: Ikenberry, D. L., Lakonishok, J. and Vermaelen, T. (1995), "Market
underreaction to open market share repurchases", Journal of Financial Economics
39(2-3), 181-208. doi:10.1016/0304-405x(95)00826-z

Rules (meta.json "rules"):
1. Instruments: PKW (buyback stocks) and SPY (the market).
2. On the last trading session of each month, set the target weight of PKW to
   +1.0 (100% of NAV long) and of SPY to -1.0 (100% of NAV short).
3. There is no timing signal and no lookback: the long-short position is held at
   all times and reset to these weights at every month-end. Gross exposure is
   2.0 and net exposure is zero.
4. The first position is opened at the first month-end on which both ETFs have a
   price.

Implementation notes
* Only the decision date's closes are needed (lookback = 1), to check that both
  ETFs have a price. If either is missing, both weights are zero.
* The engine's one forced initial decision, shortly before OOS_START, is usually
  not a month-end. The same weights are returned there: both ETFs have had prices
  at many earlier month-ends, so under rules 3 and 4 the position is already
  meant to be held.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_TICKER = "PKW"
SHORT_TICKER = "SPY"
LONG_WEIGHT = 1.0
SHORT_WEIGHT = -1.0


class Strategy(BaseStrategy):
    universe = ["PKW", "SPY"]
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices.iloc[-1]
        if pd.isna(close[LONG_TICKER]) or pd.isna(close[SHORT_TICKER]):
            return {LONG_TICKER: 0.0, SHORT_TICKER: 0.0}
        return {LONG_TICKER: LONG_WEIGHT, SHORT_TICKER: SHORT_WEIGHT}
