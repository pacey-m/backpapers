"""Small-minus-large ETF spread (IWM vs SPY), a size factor proxy.

Paper: Karki, D. and Ghimire, B. (2016), "Explaining Stock Returns in Nepal:
Application of Single and Multi-factor models", Journal of Finance and
Investment Analysis 5(3). https://ideas.repec.org/a/spt/fininv/v5y2016i3f5_3_3.html

Rules (meta.json "rules"):
1. On the last session of each month, set the target weight of IWM to +0.5 and
   of SPY to -0.5 (gross exposure 1.0, net zero).
2. Hold these weights until the next month-end, when they are reset to the same
   values. There is no signal filter, and the portfolio is always in the spread.
3. Trades execute at the next session's close under the engine's standard cost.

Implementation notes
* The weights are constant, so ``weights`` ignores prices. At each month-end
  decision it returns the same targets, and the engine trades the drifted
  holdings back to +0.5/-0.5.
* The engine's one forced initial decision (not a month-end) opens the spread
  with the same weights, so the portfolio is invested when reporting starts.
* Execution timing and costs (rule 3) are handled by the engine.
* lookback = 2: no signal needs history.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_WEIGHT = 0.5    # IWM (small caps)
SHORT_WEIGHT = -0.5  # SPY (large caps)


class Strategy(BaseStrategy):
    universe = ["IWM", "SPY"]
    rebalance = "M"
    lookback = 2

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        return {"IWM": LONG_WEIGHT, "SPY": SHORT_WEIGHT}
