"""Turn-of-the-month effect in Stacks (STX).

Paper: Can Ergün, Z. (2024), "Calendar Anomalies in NFT Coins", Ekonomi,
Politika & Finans Araştırmaları Dergisi (Journal of Research in Economics,
Politics & Finance) 9(1), 43-60. doi:10.30784/epfad.1393529

The paper measures the pattern but tests no trade; the trading rule is ours.

Rules (meta.json "rules"):
1. Trade only Stacks (STX4847-USD), on the 24/7 crypto calendar, deciding once
   a day at the daily close (24:00 UTC). The position is either long 100% of NAV
   or entirely in cash (the size is our choice).
2. The days to be held are the last calendar day of each month and calendar days
   1, 2 and 3 of the following month. A day's return runs from the previous
   day's close to that day's close, so the position spans the close of the
   second-to-last day of the month to the close of day 3.
3. Because an order fills at the next day's close, on each decision date t take
   the calendar date u = t + 2 days. If u is the last day of its month, or the
   day of the month of u is 1, 2 or 3, set the target weight to +1.0; otherwise
   set it to 0 (the order timing is our choice, made so that exactly the four
   days above are earned).
4. Apply no other filter, stop, trend condition or volatility scaling. Outside
   the four-day window the capital stays in cash, which is about 87% of all days.

Implementation notes
* The signal uses only the calendar: u is computed from the decision date, not
  from positions in the price index, so there is no look-ahead.
* The target weight (1.0 or 0.0) is returned on every decision date, including
  the engine's forced initial decision.
* No price history is needed beyond the decision date's close, so lookback = 1.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "STX4847-USD"
FILL_AND_EARN_DAYS = 2   # decide at t, fill at t+1, earn the return of t+2
FIRST_DAYS_HELD = 3      # calendar days 1..3 of the month
WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        earned = ctx.date + pd.Timedelta(days=FILL_AND_EARN_DAYS)
        is_last_day = (earned + pd.Timedelta(days=1)).month != earned.month
        hold = is_last_day or earned.day <= FIRST_DAYS_HELD
        return {TICKER: WEIGHT if hold else 0.0}
