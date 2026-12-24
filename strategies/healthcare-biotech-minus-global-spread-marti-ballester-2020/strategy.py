"""Healthcare and biotech ETFs minus global equity spread.

Paper: Marti-Ballester, C.-P. (2020), "Financial Performance of SDG Mutual
Funds Focused on Biotechnology and Healthcare Sectors", Sustainability 12(5),
2032. doi:10.3390/su12052032

Rules (meta.json "rules"):
1. Rebalance on the last session of each month using adjusted closes.
2. Target weights: XLV +25%, IBB +25%, ACWI -50%, so the book is roughly
   dollar-neutral with gross exposure of 100%.
3. Hold the weights unchanged until the next month-end. There is no signal
   filter, so the strategy is always invested.
4. Trades execute at the next session's close under the standard engine costs.

Implementation notes
* The weights are constant, so ``prices`` is not used. Every monthly decision
  returns the same targets; the engine trades back to them from the drifted
  holdings (rule 2 is a rebalance to target, not a hold-forever).
* The engine's one forced initial decision, before OOS_START, is not a
  month-end; it simply puts on the same target weights so the book is invested
  from the start.
* Execution timing and costs (rule 4) are handled by the engine.
* lookback = 5: no history is needed for the signal.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TARGET_WEIGHTS = {"XLV": 0.25, "IBB": 0.25, "ACWI": -0.50}


class Strategy(BaseStrategy):
    universe = ["XLV", "IBB", "ACWI"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        return {t: float(w) for t, w in TARGET_WEIGHTS.items()}
