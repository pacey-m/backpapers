"""Dow 50-day trading range breakout with a 10-day hold.

Paper: Brock, W., Lakonishok, J. and LeBaron, B. D. (1992), "Simple Technical
Trading Rules and the Stochastic Properties of Stock Returns", The Journal of
Finance 47(5), 1731-1764. doi:10.1111/j.1540-6261.1992.tb04681.x

Rules (meta.json "rules"):
1. The only instrument is DIA, using adjusted daily closes. The rule is evaluated
   at every session's close.
2. Resistance is the highest close of the 50 sessions before today (today
   excluded). Support is the lowest close of the same 50 sessions.
3. A buy signal occurs when today's close is greater than 1.01 times the
   resistance. A sell signal occurs when today's close is less than 0.99 times
   the support.
4. When no position is held: on a buy signal set the DIA weight to +1.0 (long
   100% of NAV); on a sell signal set it to -1.0 (short 100% of NAV); with no
   signal stay in cash (weight 0).
5. A position is held for 10 sessions from its execution close. Let k be the
   number of sessions after the entry date up to and including today. While
   k < 9, return 'no change' and ignore all new signals, in either direction.
6. When k >= 9, set the weight to 0, so that the exit fills at the next close,
   10 sessions after entry. Signals on this exit decision day are ignored; a new
   signal can be acted on from the following session.
7. Do nothing until at least 51 closes are available. The strategy is expected to
   be in cash most of the time, well over two thirds of sessions.

Implementation notes
* The entry date is the execution session, so k = ctx.sessions_held is 0 on that
  day. The exit ordered at k = 9 fills at the close 10 sessions after entry.
* Orders fill at the next session's close, before the next decision, so an entry
  or exit is never still pending when the rule is next evaluated.
* "Do nothing" with fewer than 51 closes is read as returning None.
* The expected time in cash (rule 7) is a description, not a constraint.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "DIA"
RANGE_SESSIONS = 50
UPPER_BAND = 1.01
LOWER_BAND = 0.99
EXIT_AFTER = 9  # decide the exit at k = 9 so that it fills at k = 10


class Strategy(BaseStrategy):
    universe = ["DIA"]
    rebalance = "D"
    lookback = 60

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if len(prices) < RANGE_SESSIONS + 1:
            return None

        if TICKER in ctx.holdings:
            if ctx.sessions_held(TICKER, prices) < EXIT_AFTER:
                return None
            return {TICKER: 0.0}

        close = prices[TICKER]
        today = float(close.iloc[-1])
        previous = close.iloc[-(RANGE_SESSIONS + 1):-1]
        resistance = float(previous.max())
        support = float(previous.min())

        if today > UPPER_BAND * resistance:
            return {TICKER: 1.0}
        if today < LOWER_BAND * support:
            return {TICKER: -1.0}
        return {TICKER: 0.0}
