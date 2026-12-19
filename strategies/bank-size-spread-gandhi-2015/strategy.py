"""Small-bank minus large-bank spread (KRE long, KBWB short).

Paper: Gandhi, P. and Lustig, H. N. (2015), "Size Anomalies in U.S. Bank Stock
Returns", The Journal of Finance. doi:10.1111/jofi.12235

Rules (meta.json "rules"):
1. At each month-end (last NYSE session), set the target weight of KRE to +0.5
   and the target weight of KBWB to -0.5 (dollar-neutral, gross exposure 1.0).
2. Hold until the next month-end and then reset to the same weights.
3. There is no signal filter; the position is always on once both ETFs have
   data. No leverage beyond the gross exposure of 1.0.

Implementation notes
* rebalance = "M": the engine calls ``weights`` on the last session of each
  month, where the targets are reset to +0.5 / -0.5. Between month-ends the
  positions drift with prices (rule 2).
* The engine's one forced initial decision, two sessions before OOS_START, is
  not a month-end. The same weights are returned there so the position is on
  when reporting starts, because rule 3 says the position is always on.
* "Once both ETFs have data": if either latest close is missing or not
  positive, no position is held (an empty dict). The engine normally guarantees
  valid prices, so this is only a safeguard.
* No prices are used for any signal, so lookback is minimal.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_TICKER = "KRE"
SHORT_TICKER = "KBWB"
LONG_WEIGHT = 0.5
SHORT_WEIGHT = -0.5


class Strategy(BaseStrategy):
    universe = ["KRE", "KBWB"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        last = prices.iloc[-1]
        for t in (LONG_TICKER, SHORT_TICKER):
            if t not in prices.columns:
                return {}
            px = float(last[t])
            if not math.isfinite(px) or px <= 0.0:
                return {}
        return {LONG_TICKER: LONG_WEIGHT, SHORT_TICKER: SHORT_WEIGHT}
