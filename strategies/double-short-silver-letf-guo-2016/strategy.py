"""Double short of leveraged silver ETFs (AGQ and ZSL).

Paper: Guo, K. and Leung, T. (2016), "Understanding the Tracking Errors of
Commodity Leveraged ETFs", in Commodities, Energy and Environmental Finance,
Fields Institute Communications (Springer), 39-63. arXiv:1610.09404

Rules (meta.json "rules"):
1. Trade only AGQ (the 2x long silver ETF) and ZSL (the 2x inverse silver ETF).
   No other instrument is traded or used as a signal.
2. On each rebalance date set the weight of AGQ to -0.5 and the weight of ZSL
   to -0.5 of NAV (gross exposure 1.0). There is no signal, filter, stop or
   volatility scaling: the pair is always held, and the rest of the capital
   stays in cash.
3. Rebalance on the last session of each week, restoring both shorts to -0.5.
   Between rebalances the positions drift with prices. This one-week holding
   period stands for the paper's 5-session holding period (our choice of
   calendar weeks).

Implementation notes
* The target weights are returned on every decision date (never "no change"), so
  the drift of the past week is reset each time.
* If either ETF has no valid (finite, positive) close on the decision date,
  nothing is held (the reading given by the extraction step).
* The engine's forced initial decision, which need not be a week's last session,
  opens the pair in the same way.
* Only the decision date's closes are needed, so lookback = 1.
* Trades execute at the next session's close (engine convention). Borrow fees on
  the short positions and trading costs are charged by the engine.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SHORT_WEIGHT = -0.5


class Strategy(BaseStrategy):
    universe = ["AGQ", "ZSL"]
    rebalance = "W"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices.iloc[-1]
        if not all(np.isfinite(close[t]) and close[t] > 0.0 for t in self.universe):
            return {}
        return {t: SHORT_WEIGHT for t in self.universe}
