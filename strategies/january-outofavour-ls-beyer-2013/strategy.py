"""January out-of-favour losers hedged with SPY.

Paper: Beyer, S. B., Garcia-Feijoo, L. and Jensen, G. (2013), "Can you
capitalize on the turn-of-the-year effect?", Applied Financial Economics.
doi:10.1080/09603107.2013.831168

Rules (meta.json "rules"):
1. Decisions are monthly at month-end. The strategy is invested only during
   January and is in cash in all other months.
2. At the last session of December, compute each S&P 500 member's return over
   the past 252 sessions (close at the decision date divided by close 252
   sessions earlier, minus 1). Drop stocks with missing history.
3. Rank the stocks and select the bottom 10% by return (the most
   out-of-favour). Give each selected stock an equal weight so that the long
   leg totals +1.0.
4. Hold SPY at -1.0 as a hedge. Gross exposure is 2.0.
5. At the last session of January, set all weights to 0. At every other
   month-end (February to November) keep all weights at 0.
6. The decision on the last session of December executes at the next
   session's close, and the exit decision on the last session of January also
   executes at the next session's close.

Implementation notes
* The position is opened only when ctx.is_month_end is true and the decision
  date is in December. Every other decision, including the engine's forced
  first decision (which is not a month-end), returns {}, meaning all weights
  are 0. Re-sending zeros while flat trades nothing.
* The 252-session return needs 253 rows: a stock qualifies only if both the
  decision-date close and the close 252 rows earlier are present and positive.
  lookback = 260 always covers this.
* The basket size is floor(10% of qualifying stocks), with a minimum of 1.
  Ties in return are broken by ticker (alphabetical), using a stable sort.
* SPY is the hedge only. It is excluded from the ranking.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

HEDGE = "SPY"
RET_SESSIONS = 252
DECILE = 0.10
LONG_TOTAL = 1.0
HEDGE_WEIGHT = -1.0
ENTRY_MONTH = 12


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if not (ctx.is_month_end and ctx.date.month == ENTRY_MONTH):
            return {}
        if len(prices) < RET_SESSIONS + 1 or HEDGE not in prices.columns:
            return {}

        stocks = prices.drop(columns=[HEDGE])
        now = stocks.iloc[-1]
        past = stocks.iloc[-(RET_SESSIONS + 1)]
        valid = now.notna() & past.notna() & (past > 0) & (now > 0)
        ret = (now[valid] / past[valid] - 1.0).sort_index()
        if ret.empty:
            return {}

        n = max(1, math.floor(DECILE * len(ret)))
        losers = ret.sort_values(kind="mergesort").index[:n]
        w = LONG_TOTAL / n
        out: dict[str, float] = {str(t): float(w) for t in losers}
        out[HEDGE] = float(HEDGE_WEIGHT)
        return out
