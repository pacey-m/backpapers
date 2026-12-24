"""Hong Kong turn-of-the-month effect via EWH.

Paper: McGuinness, P. B. and Harris, R. D. F. (2011), "Comparison of the
'turn-of-the-month' and lunar new year return effects in three Chinese markets:
Hong Kong, Shanghai and Shenzhen", Applied Financial Economics.
doi:10.1080/09603107.2010.548782

Rules (meta.json "rules"):
1. Use EWH daily adjusted closes on NYSE sessions. Define a turn-of-month
   window as the last NYSE session of a calendar month (L) plus the first three
   NYSE sessions of the next month (d1, d2, d3).
2. The position must be held from the close of session L-1 to the close of
   session d3, so it earns the daily returns of L, d1, d2 and d3. Because
   trades fill at the next session's close, the target weight on decision
   dates L-2, L-1, L and d1 is +1.0 (100% long EWH).
3. The target weight is 0 (cash) on every other decision date, including d2,
   which exits the position at the close of d3.
4. No shorting and no leverage. Cash earns nothing. The strategy is expected
   to be invested about 4 of every 21 sessions, so it is out of the market
   roughly 80% of the time.

Implementation notes
* The session positions come from the engine's published NYSE calendar
  (``ctx.sessions_left_in_month`` and ``ctx.session_of_month``), which is known
  in advance and so is not look-ahead. This is exact on holidays and early
  closes, so the weekday heuristic suggested in the extraction notes is not
  needed.
  - L-2: sessions_left_in_month == 2
  - L-1: sessions_left_in_month == 1
  - L:   sessions_left_in_month == 0
  - d1:  session_of_month == 1
* On every decision date the target is returned explicitly. With all of NAV in
  EWH the held weight stays at 1.0, so re-sending 1.0 trades (almost) nothing,
  and sending 0 while flat trades nothing.
* Prices are not needed for the signal; lookback is kept small.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "EWH"
LONG_WEIGHT = 1.0
SESSIONS_LEFT_IN_WINDOW = (0, 1, 2)  # L, L-1, L-2
FIRST_SESSIONS_IN_WINDOW = (1,)      # d1


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        in_window = (
            ctx.sessions_left_in_month in SESSIONS_LEFT_IN_WINDOW
            or ctx.session_of_month in FIRST_SESSIONS_IN_WINDOW
        )
        return {TICKER: LONG_WEIGHT if in_window else 0.0}
