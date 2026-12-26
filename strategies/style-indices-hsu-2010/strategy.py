"""Non-price-weighted vs cap-weighted style spread.

Paper: Hsu, J. C., Kalesnik, V. and Surti, H. (2010), "An Examination of
Traditional Style Indices", The Journal of Index Investing 1(2).
doi:10.3905/jii.2010.1.2.014

Rules (meta.json "rules"):
1. The portfolio holds two style pairs of equal size: a value pair (long PRF,
   short IWD) and a small-company pair (long PRFZ, short IWM).
2. At the last session of each month, set target weights to PRF +0.50,
   IWD -0.50, PRFZ +0.50 and IWM -0.50 of NAV (gross exposure 200%, net
   exposure 0%).
3. There is no timing signal: the same target weights are restored at every
   month-end, and positions drift with prices in between.
4. Capital not used by the positions stays as cash.

Implementation notes
* The engine's forced initial decision (not a month-end) gets the same target
  weights, so the portfolio is invested from the start of the backtest.
* The rules do not cover missing prices. If any of the four latest closes is
  missing, no position is taken, so that a pair is never left unhedged.
* The weights are exact binary fractions, so gross exposure is exactly 2.0.
* Only the latest close is needed, so lookback is 1.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LEG = 0.50
TARGETS = {"PRF": LEG, "IWD": -LEG, "PRFZ": LEG, "IWM": -LEG}


class Strategy(BaseStrategy):
    universe = ["PRF", "IWD", "PRFZ", "IWM"]
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        latest = prices.iloc[-1]
        if any(pd.isna(latest[ticker]) for ticker in self.universe):
            return {}
        return dict(TARGETS)
