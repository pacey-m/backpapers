"""Greek first-fortnight effect (GREK).

Paper: Vasileiou, E. and Samitas, A. (2015), "Does the financial crisis
influence the month and the trading month effects? Evidence from the Athens
Stock Exchange", Studies in Economics and Finance. doi:10.1108/sef-01-2014-0002

Rules (meta.json "rules"):
1. Universe: GREK only. Rebalance daily, with target weights set on each
   session's close.
2. Define trading day 1 as the first NYSE session of each calendar month. The
   strategy aims to earn GREK's close-to-close returns of trading days 1
   through 10 of each month.
3. Because orders fill at the next session's close, the target weight is 1.0
   on decision sessions from the second-to-last session of the previous month
   through trading day 8 of the current month. This fills a long at the close
   of the last session of the prior month and holds it through the close of
   trading day 10.
4. The target weight is 0 (cash) on all other decision sessions, in particular
   from trading day 9 of a month through the third-to-last session of that
   month. This exits at the close of trading day 10.
5. Never short and never lever; the weight is 0 or 1.0. Cash earns nothing.
   The strategy is expected to be out of the market about 50% of the time.

Implementation notes
* The trading-day index comes from the NYSE calendar via ctx: the decision
  session is in the long window when ctx.sessions_left_in_month <= 1 (the
  second-to-last or last session of its month) or ctx.session_of_month <= 8
  (trading days 1-8). Every other session targets 0.
* A single 100% GREK position cannot drift away from 1.0 of NAV, so when the
  target is 1.0 and GREK is already held the strategy returns None (keep)
  instead of re-sending the same weight. This changes nothing but avoids
  spurious rebalancing trades.
* Prices are not needed for the signal; lookback is kept small.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "GREK"
LAST_LONG_TRADING_DAY = 8      # decision on day 8 holds through the close of day 10
PRE_MONTH_SESSIONS_LEFT = 1    # second-to-last (1 left) and last (0 left) sessions
LONG_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        in_window = (
            ctx.sessions_left_in_month <= PRE_MONTH_SESSIONS_LEFT
            or ctx.session_of_month <= LAST_LONG_TRADING_DAY
        )
        held = ctx.holdings.get(TICKER, 0.0) > 0.0
        if in_window:
            if held:
                return None
            return {TICKER: LONG_WEIGHT}
        return {TICKER: 0.0}
