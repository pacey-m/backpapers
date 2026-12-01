"""Industry momentum (sector rotation).

Paper: Moskowitz, T. J. and Grinblatt, M. (1999), "Do Industries Explain
Momentum?", Journal of Finance 54(4), 1249-1290. doi:10.1111/0022-1082.00146

Rules (meta.json "rules"):
1. At each month-end, rank the nine sector ETFs by total return over the past
   126 sessions (about 6 months).
2. Hold the top three in equal weight (one third of NAV each) and nothing in
   the other six.
3. The portfolio is always fully invested; there are no short positions.

Ties in the ranking are broken by the order of ``universe`` (stable sort).
lookback = 130 sessions (127 are needed for the 126-session return).
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

MOM_SESSIONS = 126
TOP_N = 3


class Strategy(BaseStrategy):
    universe = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]
    rebalance = "M"
    lookback = 130

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        ret = prices.iloc[-1] / prices.iloc[-1 - MOM_SESSIONS] - 1.0
        top = ret[self.universe].sort_values(ascending=False, kind="mergesort").index[:TOP_N]
        return {t: 1.0 / TOP_N for t in top}
