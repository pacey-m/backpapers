"""Fear-state timing across commodity, Treasury and currency futures.

Paper: Shah, A. and Panchal, R. (2026), "Investor Attention, Market Sentiment and
Stock Return Predictability in the Indian Equity Market", Preprints.org.
doi:10.20944/preprints202612.2571.v1
(The trading rule is an assumption made from the abstract; see meta.json.)

Rules (meta.json "rules"):
1. Markets: GC=F, CL=F, HG=F, ZN=F, ZC=F and 6E=F. Decisions are made on the
   last session of each month, and each market is treated separately.
2. For each market, compute daily simple returns from its adjusted closes.
   Realised volatility on a date is the sample standard deviation of the 21 daily
   returns ending on that date.
3. Take this volatility at each of the last 24 month-ends, including the current
   decision date. Each month-end is the last session of its calendar month.
4. Count how many of those 24 values are strictly lower than the current one. If
   the count is 16 or more (the current value is in the top third), the market is
   in a fear state and its weight is -1/6.
5. Otherwise its weight is +1/6 (long).
6. A market without 24 valid month-end volatility values gets weight 0. The other
   markets keep their 1/6 size and nothing is redistributed.
7. Gross notional exposure is therefore at most 100% of NAV. Positions are held
   until the next month-end decision. Each market is expected to be short roughly
   a third of the time and long the rest.

Implementation notes
* Missing prices are dropped market by market before returns are computed.
* A month-end value is the last available volatility in each calendar month, so
  the decision date is the current month's value. (The engine's one forced
  initial decision is not a month-end; there the latest value stands in for it.)
* lookback = 550 sessions covers 24 month-ends plus the 21 returns before the
  earliest one.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

VOL_WINDOW = 21
MONTHS = 24
FEAR_COUNT = 16
SLICE = 1.0 / 6.0


class Strategy(BaseStrategy):
    universe = ["GC=F", "CL=F", "HG=F", "ZN=F", "ZC=F", "6E=F"]
    rebalance = "M"
    lookback = 550

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target: dict[str, float] = {}
        for ticker in self.universe:
            returns = prices[ticker].dropna().pct_change()
            vol = returns.rolling(VOL_WINDOW, min_periods=VOL_WINDOW).std().dropna()
            month_end = vol.groupby(vol.index.to_period("M")).last().iloc[-MONTHS:]
            if len(month_end) < MONTHS:
                target[ticker] = 0.0
                continue
            lower = int((month_end < month_end.iloc[-1]).sum())
            target[ticker] = -SLICE if lower >= FEAR_COUNT else SLICE
        return target
