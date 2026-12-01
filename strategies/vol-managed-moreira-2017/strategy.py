"""Volatility-managed equity.

Paper: Moreira, A. and Muir, T. (2017), "Volatility-Managed Portfolios",
Journal of Finance 72(4), 1611-1644. doi:10.1111/jofi.12513

Rules (meta.json "rules"):
1. At each month-end, compute SPY's realised variance over the last 22 sessions:
   the sum of squared daily returns, multiplied by 252/22.
2. Set the SPY weight to 0.15^2 divided by that realised variance (a 15%
   annualised volatility target).
3. Cap the weight at 1.5 (150% of NAV). Capital not invested earns the T-bill
   rate; borrowing above 100% costs the T-bill rate plus the engine's borrow
   spread (both handled by the engine).

lookback = 30 sessions (23 prices give the 22 daily returns).
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 22
TARGET_VOL = 0.15
MAX_WEIGHT = 1.5


class Strategy(BaseStrategy):
    universe = ["SPY"]
    rebalance = "M"
    lookback = 30

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        daily = prices["SPY"].pct_change().iloc[-WINDOW:]
        realised_var = float((daily ** 2).sum()) * 252.0 / WINDOW
        if realised_var <= 0.0:
            return {"SPY": MAX_WEIGHT}
        return {"SPY": min(TARGET_VOL ** 2 / realised_var, MAX_WEIGHT)}
