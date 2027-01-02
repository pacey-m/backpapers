"""Turn-of-the-month effect in South African equities (EZA).

Paper: Lobão, J. (2018), "Are African Stock Markets Inefficient? New Evidence on
Seasonal Anomalies", Scientific Annals of Economics and Business 65(3), 283-301.
doi:10.2478/saeb-2018-0023

Rules (meta.json "rules"):
1. Trade one instrument, EZA, standing in for the South African stock index. The
   decision is made every trading day.
2. The turn-of-the-month window is four trading sessions: the last session of a
   calendar month and the first three sessions of the following month. Sessions
   are NYSE sessions (our choice).
3. Hold 100% of NAV long in EZA so as to earn the close-to-close returns of
   exactly those four sessions: the position is on from the close of the
   second-to-last session of the month to the close of the third session of the
   next month. Because orders fill at the next close, set the target to 100% on
   the decision date whose second following session lies in the window.
4. On all other decision dates set the target to 0% (cash, earning nothing).
   There is no short position, filter or stop. The strategy is expected to be
   out of the market about 80% of the time.

Implementation notes
* A decision on t fills at the close of t+1, so it sets the exposure for the
  return of session t+2. The NYSE calendar position of t (from ctx) tells whether
  t+2 is in the window, without looking at any later data:
    - 2 sessions left in the month: t+2 is the last session of the month;
    - 1 session left: t+2 is the first session of the next month;
    - 0 sessions left: t+2 is the second session of the next month;
    - t is the first session of its month: t+2 is the third session.
  The target is therefore 100% from the third-to-last session of a month through
  the first session of the next. The 0% decision on the second session fills at
  the close of the third session.
* An explicit weight is returned on every decision date. Prices are not used.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "EZA"
# t+2 is in the window if t has at most this many sessions left in its month...
MAX_SESSIONS_LEFT = 2
# ...or if t is at most this session of its month.
MAX_SESSION_OF_MONTH = 1


class Strategy(BaseStrategy):
    universe = ["EZA"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        in_window = (
            ctx.sessions_left_in_month <= MAX_SESSIONS_LEFT
            or ctx.session_of_month <= MAX_SESSION_OF_MONTH
        )
        return {TICKER: 1.0 if in_window else 0.0}
