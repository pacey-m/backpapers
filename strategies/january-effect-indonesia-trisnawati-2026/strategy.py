"""January effect in Indonesian large caps (early-January window).

Paper: Trisnawati, N., Maharani, S. N., Firmansyah, R. and Sari, S. N. (2026),
"Unveiling the Persistence of January Effect: A Comparative Analysis of
Abnormal Returns in the Capital Market", Journal of Economics Finance and
Management Studies. doi:10.5281/zenodo.24861600

Rules (meta.json "rules"):
1. Use the NYSE session calendar and EIDO daily adjusted closes.
2. Entry: on the second-to-last NYSE session of December, set the target
   weight to 100% EIDO. The trade fills at the close of the last December
   session, so the position earns the returns of the first January sessions.
3. Exit: on the 6th NYSE session of January, set the target weight to 0. The
   trade fills at the close of the 7th January session, so the position is
   held for exactly the first 7 January sessions.
4. On every other session, return no change. Outside the window the portfolio
   is 100% cash, which earns nothing.
5. No leverage and no short positions.

Implementation notes
* The NYSE calendar comes from the engine's context, so no holiday logic is
  needed here. The second-to-last December session is the December session
  with ctx.sessions_left_in_month == 1. The 6th January session is the one
  with ctx.session_of_month == 6.
* If the first decision falls inside the window, the strategy does not enter
  mid-window. It returns "no change" until the next December entry date.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "EIDO"
WEIGHT = 1.0
ENTRY_SESSIONS_LEFT_DEC = 1   # second-to-last December session
EXIT_SESSION_OF_JAN = 6       # fills at the close of the 7th January session


class Strategy(BaseStrategy):
    universe = ["EIDO"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        month = ctx.date.month
        if month == 12 and ctx.sessions_left_in_month == ENTRY_SESSIONS_LEFT_DEC:
            return {TICKER: WEIGHT}
        if month == 1 and ctx.session_of_month == EXIT_SESSION_OF_JAN:
            return {TICKER: 0.0}
        return None
