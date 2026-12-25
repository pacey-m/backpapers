"""Equally weighted commodity futures basket.

Paper: Gorton, G. and Rouwenhorst, K. G. (2006), "Facts and Fantasies about
Commodity Futures", Financial Analysts Journal 62(2), 47-68.
doi:10.2469/faj.v62.n2.4083

Rules (meta.json "rules"):
1. The universe is the 23 commodity futures listed in instruments, each using
   the front contract series (CME root plus =F).
2. Rebalance at the last session of each month.
3. On each rebalance date, a market is eligible if it has a price on that date
   (or within the previous 5 sessions) and at least 21 sessions of price history.
4. Give each of the N eligible markets a long weight of +1/N of NAV, so total
   notional exposure is 100% of NAV (no leverage, no short positions).
5. Ineligible markets get a weight of 0. If no market is eligible, hold nothing.
6. There is no timing signal, volatility scaling or filter: the basket stays
   fully invested at all times.

Implementation notes
* "Within the previous 5 sessions" means at least one price in the last 6 rows
  (the decision date and the 5 before it).
* Price history is the number of non-missing prices in the window of
  lookback = 40 sessions, which leaves room above the 21 required.
* Prices are back-adjusted, so only their availability is used, not their level
  or sign.
* Every call returns an explicit weight for all 23 markets, including the
  engine's forced initial decision, which need not be a month-end.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

RECENT_ROWS = 6
MIN_HISTORY = 21
GROSS_EXPOSURE = 1.0


class Strategy(BaseStrategy):
    universe = [
        "CL=F", "BZ=F", "NG=F", "RB=F", "HO=F",
        "GC=F", "SI=F", "HG=F", "PL=F", "PA=F",
        "ZC=F", "ZS=F", "ZW=F", "KE=F", "ZM=F", "ZL=F",
        "LE=F", "HE=F", "GF=F",
        "KT=F", "YO=F", "CJ=F", "TT=F",
    ]
    rebalance = "M"
    lookback = 40

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        priced = prices[self.universe].notna()
        recent = priced.iloc[-RECENT_ROWS:].any()
        history = priced.sum()
        eligible = [
            t for t in self.universe if bool(recent[t]) and int(history[t]) >= MIN_HISTORY
        ]
        slice_weight = GROSS_EXPOSURE / len(eligible) if eligible else 0.0
        return {t: (slice_weight if t in eligible else 0.0) for t in self.universe}
