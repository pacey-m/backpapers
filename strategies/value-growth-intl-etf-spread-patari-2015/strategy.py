"""International value-minus-growth ETF spread (EAFE).

Paper: Patari, E. J. and Leivo, T. H. (2015), "A Closer Look at Value Premium:
Literature Review and Synthesis", Journal of Economic Surveys.
doi:10.1111/joes.12133

Rules (meta.json "rules"):
1. Each month-end (last NYSE session), set the target weights to +0.5 in EFV
   and -0.5 in EFG.
2. No other positions and no signal filter: the spread is held continuously.
   Gross exposure is 1.0 and net exposure is 0.
3. Weights are reset to +0.5/-0.5 at every month-end, which corrects drift.

Implementation notes
* The weights are constant and need no signal, so a short lookback suffices.
* The engine's one forced initial decision (two sessions before OOS_START,
  usually not a month-end) sets the same +0.5/-0.5 weights, so the spread is
  in place when reporting starts.
* Between month-ends the legs drift with prices; the engine does not
  re-normalise them.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_TICKER = "EFV"
SHORT_TICKER = "EFG"
LEG_WEIGHT = 0.5


class Strategy(BaseStrategy):
    universe = ["EFV", "EFG"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        return {LONG_TICKER: LEG_WEIGHT, SHORT_TICKER: -LEG_WEIGHT}
