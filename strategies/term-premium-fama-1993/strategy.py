"""Treasury term premium: long long-term, short short-term.

Paper: Fama, E. F. and French, K. R. (1993), "Common risk factors in the returns
on stocks and bonds", Journal of Financial Economics 33(1), 3-56.
doi:10.1016/0304-405x(93)90023-5

Rules (meta.json "rules"):
1. Rebalance on the last NYSE session of each month.
2. Set the weight of TLT to +1.0 (long, 100% of NAV).
3. Set the weight of SHY to -1.0 (short, 100% of NAV).
4. There is no signal or filter: the same target weights are set at every
   month-end, which restores both legs to 100% of NAV after they have drifted
   during the month.
5. Gross exposure is 2.0 and net exposure is zero. No other position is held.

Implementation notes
* The engine's forced initial decision (which is not a month-end) gets the same
  target weights, so the position is on when reporting starts.
* As the extraction notes specify, if either ticker has no price on the decision
  date, no position is held (both weights are zero).
* No history is needed, so lookback = 1 (the decision date's close only).
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_TICKER = "TLT"
SHORT_TICKER = "SHY"
LEG_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["TLT", "SHY"]
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices.iloc[-1]
        if pd.isna(close[LONG_TICKER]) or pd.isna(close[SHORT_TICKER]):
            return {}
        return {LONG_TICKER: LEG_WEIGHT, SHORT_TICKER: -LEG_WEIGHT}
