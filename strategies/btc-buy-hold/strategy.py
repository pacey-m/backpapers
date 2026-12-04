"""Bitcoin buy and hold (crypto benchmark).

Not from a paper: the benchmark every crypto strategy is compared against.

Rules (meta.json "rules"):
1. Hold 100% of NAV in bitcoin (BTC-USD) at all times.

BTC-USD is a crypto pair, so this runs on the 24/7 calendar (every UTC day).
The engine invests at the close of the last day before OOS_START, and the
monthly rebalance back to 100% trades nothing (a 100% position does not drift).
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context


class Strategy(BaseStrategy):
    universe = ["BTC-USD"]
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        return {"BTC-USD": 1.0}
