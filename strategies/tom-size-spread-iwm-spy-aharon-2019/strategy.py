"""Turn-of-month size spread (IWM minus SPY).

Paper: Aharon, D. Y. and Qadan, M. (2019), "The Size Effect Is Alive and Well,
and Hiding behind Calendar Anomalies", The Journal of Portfolio Management.
doi:10.3905/jpm.2019.1.088

Rules (meta.json "rules"):
1. Universe: IWM (long leg) and SPY (short leg). Decide daily on each session
   close.
2. Define the window as the last NYSE session of a calendar month plus the
   first three sessions of the next month (four decision dates in total).
3. On each decision date inside the window, set target weights IWM +0.5 and
   SPY -0.5 (gross exposure 1.0).
4. On every other decision date, set both weights to 0 (flat, cash earns
   nothing).
5. Trades execute at the next session close under engine conventions. The
   position is therefore opened on the next session after the last session of
   the month and closed on the session after the third session of the new
   month.
6. The strategy is in the market about 4 of roughly 21 sessions per month
   (about 19% of the time).

Implementation notes
* The window is read from the engine's NYSE calendar facts in ``ctx``:
  ``ctx.is_month_end`` (last session of the month) and
  ``ctx.session_of_month`` 1-3 (first three sessions of the month). This is
  equivalent to counting sessions in the date index, as the extraction notes
  suggest, but does not depend on the window starting at a month boundary.
* Target weights are returned on every decision date, as rule 3 and 4 say:
  inside the window the spread is reset to exactly +0.5 / -0.5 each day
  (a small rebalancing trade as the legs drift); outside it both are 0.
* No price data is needed for the signal; ``prices`` is not used.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG = "IWM"
SHORT = "SPY"
LEG_WEIGHT = 0.5
FIRST_SESSIONS = 3


class Strategy(BaseStrategy):
    universe = ["IWM", "SPY"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        in_window = ctx.is_month_end or (1 <= ctx.session_of_month <= FIRST_SESSIONS)
        if in_window:
            return {LONG: LEG_WEIGHT, SHORT: -LEG_WEIGHT}
        return {LONG: 0.0, SHORT: 0.0}
