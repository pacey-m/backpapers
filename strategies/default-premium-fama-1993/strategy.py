"""Default premium: long corporate bonds, short Treasuries.

Paper: Fama, E. F. and French, K. R. (1993), "Common risk factors in the returns
on stocks and bonds", Journal of Financial Economics 33(1), 3-56.
doi:10.1016/0304-405x(93)90023-5

Rules (meta.json "rules"):
1. Rebalance on the last NYSE session of each month.
2. Set the weight of LQD to +1.0 (long 100% of NAV).
3. Set the weight of TLT to -1.0 (short 100% of NAV).
4. There is no timing signal, filter or volatility scaling: the same two weights
   are set at every month-end, so gross exposure is reset to 200% of NAV and the
   two legs are equal in dollar terms.
5. If either ETF has no price on the decision date, hold no position in either.

Implementation notes
* The legs are matched in dollars, with no duration adjustment.
* The engine's one forced initial decision, which is not a month-end, sets the
  same two weights.
* "No price on the decision date" means a missing value in the last row of
  ``prices``. Both weights are then set to zero.
* No history is needed, so lookback = 1.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_TICKER = "LQD"
SHORT_TICKER = "TLT"
LONG_WEIGHT = 1.0
SHORT_WEIGHT = -1.0


class Strategy(BaseStrategy):
    universe = ["LQD", "TLT"]
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        latest = prices.iloc[-1]
        if pd.isna(latest[LONG_TICKER]) or pd.isna(latest[SHORT_TICKER]):
            return {LONG_TICKER: 0.0, SHORT_TICKER: 0.0}
        return {LONG_TICKER: LONG_WEIGHT, SHORT_TICKER: SHORT_WEIGHT}
