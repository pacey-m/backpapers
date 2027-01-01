"""South African beginning-of-month effect: hold trading days two and three.

Paper: Darrat, A. F. (2013), "Seasonal Anomalies: A Closer Look at the
Johannesburg Stock Exchange", Contemporary Management Research 9(2), 155-168.
doi:10.7903/cmr.10629

Rules (meta.json "rules"):
1. Trade one instrument, EZA. Trading days of a month are counted as NYSE
   sessions, starting at 1 for the first session of the calendar month (our
   choice of calendar).
2. Entry: buy EZA with 100% of NAV at the close of the first trading day of each
   month. Because orders fill at the next session's close, the target weight 1
   is set on the last session of the previous month and kept at 1 on the
   decision made on trading day 1.
3. Exit: sell the whole position at the close of the third trading day of the
   month, so the target weight 0 is set on the decision made on trading day 2.
   The position therefore earns the close-to-close returns of trading days 2 and
   3 only.
4. At all other times the weight is 0 and the capital stays in uninvested cash
   (our choice). There is no short position, filter or stop. The strategy is out
   of the market on all but two sessions a month, roughly 90% of the time.

Implementation notes
* The target is 1 when the decision date is the last NYSE session of its month
  (ctx.is_month_end) or the first one (ctx.session_of_month == 1), else 0. Both
  come from the published NYSE schedule, so no future data is needed and no
  holiday calendar has to be rebuilt here.
* The target is stated on every decision date, including trading day 1, so the
  position is kept between the two decision days.
* The signal uses only the calendar, not prices.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "EZA"
INVESTED = 1.0
FLAT = 0.0


class Strategy(BaseStrategy):
    universe = ["EZA"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        in_window = ctx.is_month_end or ctx.session_of_month == 1
        return {TICKER: INVESTED if in_window else FLAT}
