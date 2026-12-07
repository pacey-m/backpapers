"""US size premium proxy: long Russell 2000 (IWM), short S&P 500 (SPY).

Paper: Ding, M. (2026), "Post-Publication Decay of Classic Asset-Pricing
Factors: An Updated International Replication through 2026", Zenodo.
doi:10.5281/zenodo.24852975

Rules (meta.json "rules"):
1. Universe: IWM (long leg) and SPY (short leg).
2. On the last trading session of each month, set target weights to +1.0
   (100% of NAV) in IWM and -1.0 (100% of NAV) in SPY. Gross exposure is 2.0
   and net exposure is 0.
3. There is no signal or timing condition: the position is held in every
   month, and the monthly rebalance only resets both legs to equal dollar size.
4. No cash is invested: the long leg is funded by the short proceeds, and
   uninvested NAV earns nothing.
5. Trades execute at the next session's close at the engine's default cost.

Implementation notes
* rebalance = "M": the engine calls ``weights`` on each month-end session (plus
  its one forced initial decision, which is not a month-end). Every call returns
  the same fixed targets, so the position is opened at the first decision and
  reset to equal dollar legs at each month-end.
* Between month-ends the legs drift with their prices, as rule 3 implies; the
  engine does not rebalance them.
* No history is needed, so lookback is small. As a defensive guard (the engine
  guarantees prices, so this should never fire), if either latest price is
  missing or non-positive the strategy returns None (no change) rather than
  trading on bad data.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_TICKER = "IWM"
SHORT_TICKER = "SPY"
LONG_WEIGHT = 1.0
SHORT_WEIGHT = -1.0


class Strategy(BaseStrategy):
    universe = ["IWM", "SPY"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        last = prices.iloc[-1]
        for ticker in (LONG_TICKER, SHORT_TICKER):
            price = float(last[ticker])
            if not math.isfinite(price) or price <= 0.0:
                return None
        return {LONG_TICKER: LONG_WEIGHT, SHORT_TICKER: SHORT_WEIGHT}
