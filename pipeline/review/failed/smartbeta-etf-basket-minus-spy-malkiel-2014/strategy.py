"""Smart beta ETF basket minus cap-weighted market.

Paper: Malkiel, B. G. (2014), "Is Smart Beta Really Smart?", The Journal of
Portfolio Management 40(5), 127-134. doi:10.3905/jpm.2014.40.5.127

Rules (meta.json "rules"):
1. At each month-end, hold five long positions of +20% NAV each in RSP, USMV,
   MTUM, QUAL and VLUE (total long 100%).
2. At each month-end, hold a short position of -100% NAV in SPY. Gross
   exposure is 200%.
3. Rebalance to these fixed target weights at every month-end. There is no
   signal beyond the fixed spread.
4. If any long ETF has no price on the decision date, split the 100% long
   equally among the ETFs that have prices and keep SPY at -100%.

Implementation notes
* A long ETF "has a price" when its close on the decision date (the last row
  of ``prices``) is finite and positive. The engine normally guarantees this
  for all five, so rule 4 is a safeguard.
* SPY is always held at -100%, as rule 4 says. If no long ETF has a price
  (not expected), only the SPY short is held; this is the literal reading of
  rule 4.
* The engine's one forced initial decision (not a month-end) gets the same
  fixed weights.
* lookback = 5: only the decision date's close is used.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

LONGS = ["RSP", "USMV", "MTUM", "QUAL", "VLUE"]
SHORT = "SPY"
TOTAL_LONG = 1.0
SHORT_WEIGHT = -1.0


class Strategy(BaseStrategy):
    universe = ["RSP", "USMV", "MTUM", "QUAL", "VLUE", "SPY"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        last = prices.iloc[-1]
        priced = []
        for t in LONGS:
            if t in last.index:
                p = float(last[t])
                if math.isfinite(p) and p > 0.0:
                    priced.append(t)
        out: dict[str, float] = {t: 0.0 for t in LONGS}
        if priced:
            w = TOTAL_LONG / len(priced)
            for t in priced:
                out[t] = w
        out[SHORT] = SHORT_WEIGHT
        return out
