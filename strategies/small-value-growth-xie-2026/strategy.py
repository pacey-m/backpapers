"""Small value minus small growth spread (CAPM pricing-error gradient).

Paper: Xie, M., Tao, Z., Guo, Y. and Zhou, Y. (2026), "Style-Structured Pricing
Errors in the CAPM: Evidence from U.S. Size-Book-to-Market Portfolios",
Economics - Innovative and Economics Research Journal. doi:10.2478/eoik-2026-0064

Rules (meta.json "rules"):
1. Universe: IWN (Russell 2000 Value ETF) and IWO (Russell 2000 Growth ETF).
2. On the last trading session of each month, set target weights of +0.5 for
   IWN and -0.5 for IWO. Gross exposure is 1.0 and net exposure is 0.
3. There is no timing signal: the position is always on and is only reset to
   these weights each month-end.
4. No other capital is invested. The unused NAV stays in cash, which earns
   nothing.

Implementation notes
* rebalance = "M": the engine calls weights on each month-end session, and the
  same static targets are returned every time. That includes the engine's one
  forced initial decision (not a month-end), so the spread is on from the start.
* Between month-ends the two legs drift with their prices; they are reset to
  +0.5 / -0.5 at the next month-end.
* No signal uses price history, so lookback is a minimal 1 session.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_TICKER = "IWN"
SHORT_TICKER = "IWO"
LEG_WEIGHT = 0.5


class Strategy(BaseStrategy):
    universe = ["IWN", "IWO"]
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        return {LONG_TICKER: LEG_WEIGHT, SHORT_TICKER: -LEG_WEIGHT}
