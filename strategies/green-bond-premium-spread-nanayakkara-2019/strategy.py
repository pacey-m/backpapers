"""Green bond ETF minus conventional bond ETF spread.

Paper: Nanayakkara, M. and Colombage, S. R. N. (2019), "Do investors in Green
Bond market pay a premium? Global evidence", Applied Economics.
doi:10.1080/00036846.2019.1591611

Rules (meta.json "rules"):
1. At each month-end, set the target weight of GRNB to +1.0 and the target
   weight of AGG to -1.0 (dollar-neutral, gross exposure 2.0).
2. Trade at the next session's close as the engine does. Rebalance back to
   these weights every month-end, with no signal filter.
3. No cash is earned on uninvested capital.

Implementation notes
* The paper describes no trading strategy. The long-short ETF spread comes
  from meta.json, not from the paper.
* The weights are constant. Every monthly decision (and the engine's one forced
  initial decision, which is not a month-end) returns them again, so the drift
  between rebalances is reset at each month-end.
* Following the extraction notes, if the latest price of either ETF is missing
  or non-positive, the strategy returns zero weights. The engine guarantees
  that prices are present, so this is only a safeguard.
* lookback = 5 sessions: only the latest close is used. GRNB has traded since
  2017-03, so its history covers this window before 2018.
* Gross exposure is exactly 2.0, the engine's maximum. Cash is handled by the
  engine.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

GREEN = "GRNB"
CONVENTIONAL = "AGG"
LONG_WEIGHT = 1.0
SHORT_WEIGHT = -1.0


class Strategy(BaseStrategy):
    universe = ["GRNB", "AGG"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        last = prices.iloc[-1]
        for t in (GREEN, CONVENTIONAL):
            p = float(last[t])
            if not math.isfinite(p) or p <= 0.0:
                return {GREEN: 0.0, CONVENTIONAL: 0.0}
        return {GREEN: LONG_WEIGHT, CONVENTIONAL: SHORT_WEIGHT}
