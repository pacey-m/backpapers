"""REIT vs mixed-asset relative return rotation.

Paper: Lee, S. (2010), "The Changing Benefit of REITs to the Mixed-Asset
Portfolio", Journal of Real Estate Portfolio Management.
doi:10.1080/10835547.2010.12089876

The paper does not propose a trading rule; this rotation is our tradable
interpretation of its relative-performance conclusion (see meta.json).

Rules (meta.json "rules"):
1. At each month-end, compute the 12-month return (252 sessions) of VNQ, SPY
   and IEF from adjusted closes.
2. Mix return = 0.6 * SPY return + 0.4 * IEF return.
3. If VNQ 12-month return > mix return: weights VNQ +0.5, SPY -0.3, IEF -0.2.
4. Otherwise: weights VNQ -0.5, SPY +0.3, IEF +0.2.
5. Gross exposure is 1.0 and net exposure is 0. Rebalance monthly and execute
   at the next close.

Implementation notes
* The 12-month return is close[t] / close[t - 252 sessions] - 1, using the
  decision date's close (the month-end close) and the close 252 sessions
  earlier (253 rows). lookback = 300 sessions leaves room for that.
* A tie (VNQ return equal to the mix return) falls under "Otherwise" (rule 4),
  as written.
* The engine's one forced initial decision, two sessions before OOS_START, is
  not a month-end; there the latest close stands in for the month-end close.
* Execution at the next close is handled by the engine (EXEC_LAG).
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 252
MIX_SPY = 0.6
MIX_IEF = 0.4
W_VNQ = 0.5
W_SPY = 0.3
W_IEF = 0.2


class Strategy(BaseStrategy):
    universe = ["VNQ", "SPY", "IEF"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        ret = prices.iloc[-1] / prices.iloc[-(WINDOW + 1)] - 1.0
        mix = MIX_SPY * float(ret["SPY"]) + MIX_IEF * float(ret["IEF"])
        if float(ret["VNQ"]) > mix:
            return {"VNQ": W_VNQ, "SPY": -W_SPY, "IEF": -W_IEF}
        return {"VNQ": -W_VNQ, "SPY": W_SPY, "IEF": W_IEF}
