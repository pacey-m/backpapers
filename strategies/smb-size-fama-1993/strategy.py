"""Small-minus-big size factor with Russell style ETFs (SMB).

Paper: Fama, E. F. and French, K. R. (1993), "Common risk factors in the returns
on stocks and bonds", Journal of Financial Economics 33(1), 3-56.
doi:10.1016/0304-405x(93)90023-5

Rules (meta.json "rules"):
1. Rebalance at the close-based decision on the last session of each month.
2. Set the long (small-cap) side to +50% of NAV in IWN and +50% of NAV in IWO.
3. Set the short (large-cap) side to -50% of NAV in IWD and -50% of NAV in IWF.
4. There is no timing signal or filter: the same four target weights are set at
   every month-end, giving 100% long, 100% short, 200% gross and zero net
   dollar exposure. Between rebalances the positions drift with prices.
5. No beta hedge and no volatility scaling are applied.

Implementation notes
* The weights are constants, so no price history is needed (lookback = 1). Gross
  exposure is exactly 2.0, the engine's limit.
* The engine's one forced initial decision, which is usually not a month-end,
  gets the same target weights so the portfolio is invested from the start.
* The rules do not cover missing data. If any of the four ETFs has no price on
  the decision date, nothing is traded (existing positions are kept, or the
  portfolio stays in cash if nothing is held yet).
* The engine executes the trade at the close of the session after the decision.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TARGET_WEIGHTS = {
    "IWN": 0.5,
    "IWO": 0.5,
    "IWD": -0.5,
    "IWF": -0.5,
}


class Strategy(BaseStrategy):
    universe = ["IWN", "IWO", "IWD", "IWF"]
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        close = prices.iloc[-1]
        if close[self.universe].isna().any():
            return None
        return dict(TARGET_WEIGHTS)
