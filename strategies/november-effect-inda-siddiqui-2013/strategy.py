"""November effect in Indian equities (INDA).

Paper: Siddiqui, T. A. and Narula, I. (2013), "Market Efficiency and Anomalies:
Evidences from S&P CNX NIFTY", Vision: The Journal of Business Perspective.
doi:10.1177/0972262913496728

Rules (meta.json "rules"):
1. Decide at each month-end session (monthly rebalance).
2. If the month just ended is October, set INDA weight to +1.0. The order fills
   at the next session's close, which is the first November session.
3. If the month just ended is November, set INDA weight to 0 (cash). The order
   fills at the next session's close, at the start of December.
4. For every other month-end, the weight is 0. Cash earns nothing.
5. The strategy is therefore invested about one month per year and in cash
   about 11/12 of the time.

Implementation notes
* "The month just ended" is the calendar month of the decision date ctx.date.
  INDA is held only when the decision date is the last session of October
  (ctx.is_month_end and month == 10); every other decision targets 0.
* The engine's forced first decision (late December, not a month-end) therefore
  targets 0, as rule 4 implies.
* Prices are not needed for the signal; a small lookback is kept only because
  the contract requires one.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "INDA"
ENTRY_MONTH = 10  # October month-end -> hold through November
WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["INDA"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if ctx.is_month_end and ctx.date.month == ENTRY_MONTH:
            return {TICKER: WEIGHT}
        return {TICKER: 0.0}
