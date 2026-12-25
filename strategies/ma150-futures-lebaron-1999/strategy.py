"""150-day moving average long/short on non-currency futures.

Paper: LeBaron, B. D. (1999), "Technical trading rule profitability and foreign
exchange intervention", Journal of International Economics 49(1), 125-143.
doi:10.1016/s0022-1996(98)00061-0

The paper studies foreign exchange. Applying its moving-average rule to these
futures is an extension (see meta.json "replication").

Rules (meta.json "rules"):
1. The universe is twelve futures: ES=F, NQ=F, ZN=F, ZB=F, CL=F, NG=F, GC=F,
   HG=F, ZC=F, ZS=F, ZW=F and LE=F. Each uses the front contract's
   back-adjusted daily price series.
2. Decide at every daily close (rebalance D).
3. For each market, compute the simple average of its last 150 available daily
   back-adjusted prices, including the decision day's price.
4. If the decision day's price is above the average, the market's target weight
   is +1/12 of NAV (long notional). If it is below, the target weight is -1/12
   (short notional). If it equals the average exactly, the weight is 0.
5. A market with fewer than 150 prices gets weight 0. Its slice is not
   redistributed to the other markets.
6. Gross notional exposure is therefore 100% of NAV when all twelve markets have
   a signal. There is no volatility scaling, band filter, stop-loss or other
   filter.
7. Positions are reset to these target weights each day. The strategy is always
   long or short in each market, never deliberately in cash.

Implementation notes
* Missing values are dropped market by market, so "last 150 available prices"
  counts only that market's own prices.
* If a market has no price on the decision date, its latest available price
  stands in for the decision day's price.
* A price is only compared with the average of its own back-adjusted series.
* All twelve target weights are returned on every call (never "no change").
* lookback = 200 sessions leaves room for gaps around the 150 prices needed.
* Trades execute at the next session's close (handled by the engine).
* Futures contracts are large, so a small account cannot hold these exact
  weights.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

MARKETS = [
    "ES=F", "NQ=F", "ZN=F", "ZB=F", "CL=F", "NG=F",
    "GC=F", "HG=F", "ZC=F", "ZS=F", "ZW=F", "LE=F",
]
SMA_DAYS = 150
SLICE = 1.0 / 12.0


class Strategy(BaseStrategy):
    universe = list(MARKETS)
    rebalance = "D"
    lookback = 200

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        targets: dict[str, float] = {}
        for ticker in self.universe:
            history = prices[ticker].dropna()
            if len(history) < SMA_DAYS:
                targets[ticker] = 0.0
                continue
            last = float(history.iloc[-1])
            average = float(history.iloc[-SMA_DAYS:].mean())
            if last > average:
                targets[ticker] = SLICE
            elif last < average:
                targets[ticker] = -SLICE
            else:
                targets[ticker] = 0.0
        return targets
