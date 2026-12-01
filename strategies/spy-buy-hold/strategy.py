"""S&P 500 buy and hold (benchmark).

Not from a paper: the default benchmark every strategy is compared against.

Rules (meta.json "rules"):
1. Hold 100% of NAV in SPY at all times.

The engine invests at the close of the last session before OOS_START, and the
monthly rebalance back to 100% trades nothing (a 100% position does not drift).
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context


class Strategy(BaseStrategy):
    universe = ["SPY"]
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        return {"SPY": 1.0}
