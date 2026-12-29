"""Fiscal year-end month effect: long the market in July.

Paper: Karki, D. and Ghimire, B. (2016), "Explaining Stock Returns in Nepal:
Application of Single and Multi-factor models", Journal of Finance and
Investment Analysis 5(3), 59-77.
https://ideas.repec.org/a/spt/fininv/v5y2016i3f5_3_3.html

Rules (meta.json "rules"):
1. Trade one equity market proxy, INDA, long only (our choice of proxy; the
   paper studies the Nepalese market, and its July effect is strongest for the
   market's excess return).
2. Enter so that the position is bought at the close of the last session of
   June: on the second-to-last trading session of June, set the INDA weight to
   1.0 (100% of NAV), so the July dummy month is held in full.
3. Exit so that the position is sold at the close of the last session of July,
   the fiscal year-end month: on the second-to-last trading session of July, set
   the INDA weight to 0.
4. On all other days return no change. From August to June the portfolio is in
   cash, so it is out of the market about eleven months in twelve. There are no
   other filters, stops, stock sorts or short positions (our choice to turn the
   dummy regression into a long-or-cash position).

Implementation notes
* The second-to-last session of a month is the one with exactly one session left
  after it (ctx.sessions_left_in_month == 1), taken from the exchange calendar,
  which is published in advance. The order fills at the next session's close,
  which is the last session of that month.
* The strategy starts flat. If it starts during July, it stays flat until the
  next June entry.
* Only the calendar is used, not prices.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "INDA"
ENTRY_MONTH = 6
EXIT_MONTH = 7
SESSIONS_LEFT_AT_DECISION = 1
LONG_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["INDA"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if ctx.sessions_left_in_month != SESSIONS_LEFT_AT_DECISION:
            return None
        if ctx.date.month == ENTRY_MONTH:
            return {TICKER: LONG_WEIGHT}
        if ctx.date.month == EXIT_MONTH:
            return {TICKER: 0.0}
        return None
