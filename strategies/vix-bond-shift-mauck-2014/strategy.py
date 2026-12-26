"""Shift from stocks to bond ETFs when the VIX rises.

Paper: Mauck, N. (2014), "An Analysis of the Growth in the Fixed Income ETF
Market", Journal of Stock & Forex Trading. doi:10.4172/2168-9458.1000130
(The paper relates VIX changes to bond ETF volume. The switching rule is our own
derivation; see meta.json "replication".)

Rules (meta.json "rules"):
1. Decide on the last session of each month.
2. Take the ^VIX closing level on this month-end and on the previous month-end
   (the last session of the previous calendar month).
3. If this month-end's VIX close is strictly higher than the previous
   month-end's, hold one third of NAV in each of LQD, BNDX and EMB, and nothing
   in SPY.
4. Otherwise (VIX unchanged or lower), hold 100% of NAV in SPY and nothing in
   the bond ETFs.
5. ^VIX is a signal only and always has zero weight. There is no leverage and no
   short position.
6. The rule is expected to be out of the stock market a little under half of
   the time. (A description of the expected behaviour; nothing to implement.)

Implementation notes
* A month-end VIX value is the last available ^VIX close within that calendar
  month, after forward-filling any missing value.
* The decision date counts as this month's end. This also applies to the
  engine's one forced initial decision, which is not a month-end.
* If there is no previous month-end VIX value or the current one is missing,
  nothing is held.
* lookback = 60 sessions always reaches back to the previous month-end.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL = "^VIX"
EQUITY = "SPY"
BONDS = ["LQD", "BNDX", "EMB"]


class Strategy(BaseStrategy):
    universe = ["SPY", "LQD", "BNDX", "EMB", "^VIX"]
    rebalance = "M"
    lookback = 60

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {ticker: 0.0 for ticker in self.universe}

        vix = prices[SIGNAL].ffill()
        month_end = vix.groupby(prices.index.to_period("M")).last()
        if len(month_end) < 2:
            return target

        current = float(month_end.iloc[-1])
        previous = float(month_end.iloc[-2])
        if pd.isna(current) or pd.isna(previous):
            return target

        if current > previous:
            for ticker in BONDS:
                target[ticker] = 1.0 / len(BONDS)
        else:
            target[EQUITY] = 1.0
        return target
