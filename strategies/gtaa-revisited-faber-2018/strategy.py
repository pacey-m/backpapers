"""Tactical asset allocation revisited: 10-month trend filter on five asset classes.

Paper: Faber, M. (2018), "Practical Applications of A Quantitative Approach to
Tactical Asset Allocation Revisited 10 Years Later", Practical Applications.
doi:10.3905/pa.6.1.279

Rules (meta.json "rules"):
1. The portfolio has five equal slices of 20% of NAV, one each for VTI, EFA,
   IEF, VNQ and DBC.
2. Decisions are made monthly, on the last session of each month.
3. For each ETF, take the adjusted close on the last session of each month.
   Compute the simple average of the 10 most recent month-end closes, including
   the current one.
4. If the ETF's current month-end close is strictly above its 10-month average,
   set its target weight to 0.20.
5. Otherwise set its target weight to 0. The slice stays in uninvested cash and
   is not redistributed to the other ETFs.
6. Reset held slices to 20% at every monthly rebalance. There is no shorting and
   no leverage.
7. Each slice is expected to be out of the market roughly 30% of the time.

Implementation notes
* Month-end closes are the last available close of each calendar month in the
  window, so the decision date's close is the current month-end close. The
  engine's one forced initial decision is not a month-end; there the latest
  close stands in for it.
* An ETF with fewer than 10 month-end observations gets weight 0.
* Rule 7 describes the expected behaviour and is not a trading condition, so it
  is not enforced.
* Cash earns nothing in the engine.
* lookback = 260 sessions (about 12 months) always contains at least 10
  month-ends.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SMA_MONTHS = 10
SLICE = 0.20


class Strategy(BaseStrategy):
    universe = ["VTI", "EFA", "IEF", "VNQ", "DBC"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        target: dict[str, float] = {}
        for ticker in self.universe:
            closes = month_end[ticker].dropna()
            if len(closes) < SMA_MONTHS:
                target[ticker] = 0.0
                continue
            average = closes.iloc[-SMA_MONTHS:].mean()
            target[ticker] = SLICE if closes.iloc[-1] > average else 0.0
        return target
