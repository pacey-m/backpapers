"""Santa Claus rally on QQQ (year-end window).

Paper: Agrrawal, P. and Skaves, M. (2015), "Seasonality in Stock and Bond ETFs
(2001-2014): The Months Are Getting Mixed Up but Santa Delivers on Time",
The Journal of Investing 24(3), 129-. doi:10.3905/joi.2015.24.3.129

Rules (meta.json "rules"):
1. Instrument: QQQ only. Rebalance daily on NYSE sessions.
2. Define the Santa window for each calendar year: the last five NYSE sessions
   of December plus the first two NYSE sessions of the following January
   (seven sessions in total).
3. On each decision date that falls inside the window, set the target weight of
   QQQ to +1.0 (100% of NAV). On every other decision date, set it to 0.
4. Cash earns nothing. The strategy is expected to be out of the market about
   97% of the time.
5. The engine fills orders at the next session's close, so the position
   effectively starts one session after the first window date and ends one
   session after the last. Keep the rule as stated and do not shift the window
   to compensate.

Implementation notes
* Window membership comes from the published NYSE calendar via ``ctx``:
  a December date is one of the last five sessions when
  ``sessions_left_in_month <= 4``; a January date is one of the first two
  sessions when ``session_of_month <= 2``. The January sessions belong to the
  window of the preceding December, which is the same thing for a daily rule.
* The target weight is returned on every decision date, as rule 3 states.
  A fully invested QQQ position stays at exactly 100% of NAV, so re-sending
  1.0 inside the window trades nothing; re-sending 0.0 outside it is also free.
* No price history is needed; lookback is kept small.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "QQQ"
DEC_LAST_SESSIONS = 5
JAN_FIRST_SESSIONS = 2
IN_WEIGHT = 1.0


def in_santa_window(ctx: Context) -> bool:
    month = ctx.date.month
    if month == 12:
        return ctx.sessions_left_in_month <= DEC_LAST_SESSIONS - 1
    if month == 1:
        return ctx.session_of_month <= JAN_FIRST_SESSIONS
    return False


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        return {TICKER: IN_WEIGHT if in_santa_window(ctx) else 0.0}
