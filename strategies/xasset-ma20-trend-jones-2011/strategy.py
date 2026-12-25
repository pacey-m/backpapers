"""Short-term 20-day trend on bond, commodity and currency futures.

Paper: Jones, T. L. (2011), "A Look at the Use of VIX Futures in Investment
Portfolios: Buy-and-Hold versus Tactical Allocations", The Journal of Trading
6(2). doi:10.3905/jot.2011.6.2.022
(Applying the trend idea to these futures is an extension; see meta.json
"replication".)

Rules (meta.json "rules"):
1. The universe is twelve futures: ZN=F, ZB=F, CL=F, NG=F, GC=F, HG=F, ZC=F,
   ZS=F, LE=F, 6E=F, 6J=F and 6A=F (front contract, back-adjusted prices).
2. On every session, for each future, compute the simple average of its last 20
   daily closes, including the current session's close.
3. If the future's current close is strictly above that 20-session average, its
   target weight is +1/12 of NAV in notional exposure; otherwise its target
   weight is 0. There are no short positions.
4. Each market's slice is fixed at 1/12: slices of markets that are out are not
   redistributed to the others. Gross exposure is therefore between 0% and 100%
   of NAV, with no volatility scaling or leverage.
5. A future with fewer than 20 available closes gets a weight of 0.
6. Target weights are returned on every session and are traded at the next
   session's close. Each market is expected to be out of the portfolio roughly
   half of the time.

Implementation notes
* Missing values are dropped per market before taking the last 20 closes. A
  market with no price on the decision date uses its latest available close as
  the current close.
* All twelve weights are returned on every session, zeros included.
* Prices are back-adjusted, so they are only compared with their own moving
  average.
* lookback = 40 sessions leaves room for missing values around the 20 closes
  needed.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SMA_DAYS = 20
SLICE = 1.0 / 12.0


class Strategy(BaseStrategy):
    universe = [
        "ZN=F", "ZB=F", "CL=F", "NG=F", "GC=F", "HG=F",
        "ZC=F", "ZS=F", "LE=F", "6E=F", "6J=F", "6A=F",
    ]
    rebalance = "D"
    lookback = 40

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target: dict[str, float] = {}
        for ticker in self.universe:
            closes = prices[ticker].dropna().iloc[-SMA_DAYS:]
            in_trend = len(closes) == SMA_DAYS and float(closes.iloc[-1]) > float(closes.mean())
            target[ticker] = SLICE if in_trend else 0.0
        return target
