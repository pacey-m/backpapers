"""Turn-of-the-month effect in South African equities (EZA).

Paper: Lobão, J. (2018), "Are African Stock Markets Inefficient? New Evidence
on Seasonal Anomalies", Scientific Annals of Economics and Business.
doi:10.2478/saeb-2018-0023

Rules (meta.json "rules"):
1. Universe: the single ETF EZA. Rebalance daily; use only NYSE session dates
   in the price history.
2. On each decision date, identify the session's position in its calendar
   month, counting from the first session (1, 2, 3, ...), and whether it is
   the last session of the month.
3. Target weight in EZA = +1.0 if the decision date is the last session of a
   calendar month or one of the first 3 sessions of a calendar month.
   Otherwise the target weight is 0 (cash).
4. Orders fill at the next session's close. In practice the position is bought
   at the close of the first session of the new month (the session after the
   month-end decision) and sold at the close of the 4th session of the month.
   It is held for about 3 sessions of returns per month.
5. No shorting and no leverage. Cash earns nothing. The strategy is expected
   to be out of the market about 80% of the time.

Implementation notes
* The session's position in its month and the month-end flag come from the
  engine's NYSE calendar (ctx.session_of_month, ctx.is_month_end). The NYSE
  schedule is published in advance, so this is not look-ahead.
* The target weight is returned on every decision date (no "no change"
  logic), as the rules state a target weight per date. While in the window,
  re-sending 1.0 resets EZA to exactly 100% of NAV each day.
* The price history is not needed for the signal; lookback is kept small.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "EZA"
FIRST_SESSIONS = 3
WEIGHT_IN = 1.0


class Strategy(BaseStrategy):
    universe = ["EZA"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        in_window = ctx.is_month_end or ctx.session_of_month <= FIRST_SESSIONS
        return {TICKER: WEIGHT_IN if in_window else 0.0}
