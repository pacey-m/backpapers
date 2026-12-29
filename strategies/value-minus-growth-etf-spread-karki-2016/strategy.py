"""High-minus-low value spread across small and large stocks (ETF proxy).

Paper: Karki, D. and Ghimire, B. (2016), "Explaining Stock Returns in Nepal:
Application of Single and Multi-factor models", Journal of Finance and
Investment Analysis 5(3), 59-77.
https://ideas.repec.org/a/spt/fininv/v5y2016i3f5_3_3.html

Rules (meta.json "rules"):
1. The four legs stand for the paper's size-by-value portfolios: IWN for small
   high book-to-market, IWD for big high book-to-market, IWO for small low
   book-to-market and IWF for big low book-to-market. The middle book-to-market
   group is not traded.
2. At the close of the last session of each month, set the target weights to
   IWN +0.5, IWD +0.5, IWO -0.5 and IWF -0.5 of NAV. This is the average of the
   two high portfolios minus the average of the two low portfolios, with 100%
   long and 100% short.
3. No signal is computed and the direction never changes. The weights are reset
   to these targets every month (our choice). The annual re-sorting of stocks
   into size and value groups is done inside the indices that the ETFs track.

Implementation notes
* The targets are constant, so every call returns them, including the engine's
  forced initial decision before the out-of-sample start (not a month-end).
* Each weight is exactly +/-0.5, so gross exposure is exactly 2.0.
* No price history is used, so lookback = 1.
* Orders execute as the engine defines (EXEC_LAG after the decision date).
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LEG = 0.5
TARGET_WEIGHTS = {
    "IWN": LEG,   # small value
    "IWD": LEG,   # large value
    "IWO": -LEG,  # small growth
    "IWF": -LEG,  # large growth
}


class Strategy(BaseStrategy):
    universe = ["IWN", "IWD", "IWO", "IWF"]
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        return dict(TARGET_WEIGHTS)
