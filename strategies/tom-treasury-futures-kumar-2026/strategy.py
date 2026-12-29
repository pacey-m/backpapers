"""Turn of the month in Treasury futures (5-year, 10-year, 30-year).

Paper: Parveen Kumar, N. K. (2026), "Backtest Validator: a test battery for
killing false positives in trading-signal research", Zenodo (CERN European
Organization for Nuclear Research). doi:10.5281/zenodo.25536055
The paper tests the window on US stock indexes only; applying it to Treasury
futures is an extension that is not in the paper.

Rules (meta.json "rules"):
1. Take the paper's turn-of-the-month window, which it tests on stock indexes,
   and apply it to the ZF=F, ZN=F and ZB=F futures (the choice of Treasuries is
   our extension, not in the paper). The window is four NYSE sessions: the last
   session of a month and the first three sessions of the following month. The
   strategy is meant to earn the close-to-close returns of exactly these four
   sessions.
2. Decide daily. Because an order fills at the next session's close, at the
   close of session t look at the session two ahead (t+2) on the NYSE calendar:
   the target is long if t+2 is the last session of its month or one of the
   first three sessions of its month, and flat otherwise. The position is
   therefore entered at the close of the second-to-last session of a month and
   exited at the close of the third session of the next month.
3. When long, give each of the three futures a weight of +1/3 of NAV in notional
   terms, so total exposure is 100% (our choice). When flat, all three weights
   are 0. There are no short positions.
4. Trade only when the target changes between long and flat; on all other days
   return no change. There is no trend filter, volatility scaling or stop. The
   strategy is expected to be out of the market about 80% of the time.

Implementation notes
* The position of t+2 in the NYSE calendar follows from the engine's calendar
  facts about t (every month has far more than three sessions):
  - 2 sessions left after t: t+2 is the last session of the month;
  - 1 or 0 sessions left: t+2 is the 1st or 2nd session of the next month;
  - t is the 1st session of its month: t+2 is the 3rd session.
  So the target is long if ctx.sessions_left_in_month <= 2 or
  ctx.session_of_month == 1. These come from the published schedule, so no
  future price data is used and no separate holiday calendar is built here.
  Any one-off market closure is treated as the engine's calendar treats it.
* The current state (long or flat) is read from ctx.holdings. A first decision
  taken inside a window therefore enters straight away.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SESSIONS_AHEAD = 2          # an order decided at t earns returns from session t+2
FIRST_SESSIONS = 3          # sessions of the new month inside the window
TOTAL_EXPOSURE = 1.0


class Strategy(BaseStrategy):
    universe = ["ZF=F", "ZN=F", "ZB=F"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        # t+2 is the last session of t's month, or one of the next month's first sessions.
        near_month_end = ctx.sessions_left_in_month <= SESSIONS_AHEAD
        # t+2 is still among the first sessions of t's own month.
        near_month_start = ctx.session_of_month + SESSIONS_AHEAD <= FIRST_SESSIONS
        target_long = near_month_end or near_month_start

        held = any(t in ctx.holdings for t in self.universe)
        if target_long == held:
            return None

        weight = TOTAL_EXPOSURE / len(self.universe) if target_long else 0.0
        return {t: weight for t in self.universe}
