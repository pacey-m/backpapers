"""Value minus growth factor (HML) with style ETFs.

Paper: Fama, E. F. and French, K. R. (1993), "Common risk factors in the returns
on stocks and bonds", Journal of Financial Economics 33(1), 3-56.
doi:10.1016/0304-405x(93)90023-5

Rules (meta.json "rules"):
1. At the last trading session of each month, set the target weights to:
   IWD +50%, IWN +50%, IWF -50%, IWO -50%.
2. The long side (value) is 100% of NAV and the short side (growth) is 100% of
   NAV, each split equally between large caps and small caps, so gross exposure
   is 200% and net exposure is zero.
3. There is no timing signal: the same weights are restored at every month-end,
   and positions drift with prices in between.
4. Trades are made only when all four ETFs have a price on the decision date.
   No other assets are held.

Implementation notes
* The engine's forced initial decision before OOS_START is usually not a
  month-end. The same target weights are set there too, so the portfolio is
  invested when reporting starts.
* If any of the four prices is missing on the decision date, nothing is traded
  (None): existing positions are kept, and nothing is opened if none exist.
* No signal uses price history, so lookback is a single session.
* Borrow and trading costs are charged by the engine.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TARGET_WEIGHTS = {"IWD": 0.50, "IWN": 0.50, "IWF": -0.50, "IWO": -0.50}


class Strategy(BaseStrategy):
    universe = ["IWD", "IWF", "IWN", "IWO"]
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        latest = prices.iloc[-1].reindex(self.universe)
        if latest.isna().any():
            return None
        return dict(TARGET_WEIGHTS)
