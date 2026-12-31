"""Risk Parity.

Source: Edward Qian (2005), "Risk Parity Portfolios: Efficient Portfolios through True
Diversification".

Rules (meta.json "rules"):
1. On the last session of each month, weight SPY, IEF and DBC by one over their volatility of
   the last 252 sessions.
2. Scale the mix to 10% annual volatility, measured on the same sessions, with total exposure of
   at most 200%.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

DAYS, TARGET, MAX_GROSS = 252, 0.10, 2.0


class Strategy(BaseStrategy):
    universe = ['SPY', 'IEF', 'DBC']
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        r = prices.pct_change().iloc[-DAYS:]
        w = 1 / r.std()
        w = w / w.sum()
        vol = float((r @ w).std()) * 252 ** 0.5
        w = w * min(TARGET / vol, MAX_GROSS * 0.999)
        return {t: float(w[t]) for t in self.universe}
