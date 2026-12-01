"""Turn-of-the-month effect.

Paper: McConnell, J. J. and Xu, W. (2008), "Equity Returns at the Turn of the
Month", Financial Analysts Journal 64(2), 49-64. doi:10.2469/faj.v64.n2.11

Rules (meta.json "rules"):
1. Be invested 100% in SPY for the turn-of-the-month window: the last NYSE
   session of each month and the first three sessions of the next month,
   earning those four daily returns.
2. Hold cash earning the T-bill rate on all other days.
3. Because the engine executes each order one session after the decision, the
   target is 100% SPY on decision dates with two or fewer sessions left in the
   month, or on the first session of a month; otherwise the target is 0%.

Why rule 3 gives rule 1 (EXEC_LAG = 1; a position bought at the close of day d
earns day d+1's return):
    decide at "2 sessions left"   -> buy at close of "1 left" -> earn the last session
    decide at "1 left" / "0 left" / first session -> stay in -> earn sessions 1, 2, 3
    decide at second session (target 0) -> sell at close of session 3 -> cash from session 4
tests/test_strategies.py checks this on synthetic data.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context


class Strategy(BaseStrategy):
    universe = ["SPY"]
    rebalance = "D"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        in_window = ctx.sessions_left_in_month <= 2 or ctx.session_of_month == 1
        return {"SPY": 1.0 if in_window else 0.0}
