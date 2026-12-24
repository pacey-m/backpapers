"""UK small-minus-large ETF spread (SMB proxy).

Paper: Gregory, A., Tharyan, R. and Christidis, A. (2013), "Constructing and
Testing Alternative Versions of the Fama-French and Carhart Models in the UK",
Journal of Business Finance & Accounting. doi:10.1111/jbfa.12006

Rules (meta.json "rules"):
1. Universe: EWUS (long leg) and EWU (short leg). Both are traded.
2. There is no signal. The strategy is a static spread.
3. On the last session of each month, set target weights to +0.5 for EWUS and
   -0.5 for EWU, so gross exposure is 1.0 and net exposure is 0.
4. Trades execute at the next session's close. Hold until the next month-end
   rebalance, when the weights are reset to +0.5 and -0.5.
5. No cash is invested beyond the two legs.

Implementation notes
* rebalance = "M": the engine calls weights on each month-end (plus one forced
  initial decision, which also sets the spread), and holdings drift in between.
* Defensive check from the extraction notes: if either latest close is missing
  or not a positive finite number, hold nothing (zero weights). The engine
  normally never passes missing prices, so this should not trigger.
* lookback = 5: only the latest close is inspected, for that check.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_LEG = "EWUS"
SHORT_LEG = "EWU"
LEG_WEIGHT = 0.5


class Strategy(BaseStrategy):
    universe = ["EWUS", "EWU"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        last = prices.iloc[-1]
        for ticker in (LONG_LEG, SHORT_LEG):
            value = float(last[ticker]) if ticker in last.index else float("nan")
            if not math.isfinite(value) or value <= 0.0:
                return {LONG_LEG: 0.0, SHORT_LEG: 0.0}
        return {LONG_LEG: LEG_WEIGHT, SHORT_LEG: -LEG_WEIGHT}
