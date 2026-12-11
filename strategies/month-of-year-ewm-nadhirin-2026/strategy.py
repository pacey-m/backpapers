"""Month-of-the-year seasonal timing on Malaysian equities (EWM).

Paper: Nadhirin, N. F. S. M., Yusoff, Z. Z. M., Roslen, S. N. M., Mohd-Rashid, R.
and Suryani, A. (2026), "The Architecture of Islamic Capital: How Screening
Frameworks Shape Weekly and Monthly Return Patterns", Zenodo.
doi:10.5281/zenodo.24975815

Rules (meta.json "rules"):
1. On the last session of each month (decision date t), take month-end adjusted
   closes of EWM from the available price history (up to about 700 sessions).
   Compute simple monthly returns as close at month-end m divided by close at
   month-end m-1, minus 1. Use only complete calendar months, and only months
   whose previous month-end close is also in the window.
2. Identify the calendar month that follows the decision date (for example, at
   the end of March the target month is April).
3. Average all past monthly EWM returns in the window that fall in that same
   calendar month. This is an expanding set within the available history,
   roughly 2 to 3 observations per calendar month.
4. If the average is strictly positive, set the EWM weight to 1.0 for the next
   month. If it is zero or negative, or no past observation of that calendar
   month exists, set the weight to 0 (cash, earning nothing).
5. Long-only, no leverage. The position is re-evaluated at every month-end.

Implementation notes
* Month-end closes are the last close of each calendar month in the window.
  The first month in the window has no previous month-end close, so its return
  is dropped (pct_change NaN). Its last close is a true month-end close and
  serves as the base for the second month's return.
* On a month-end decision date the current month is complete and is included.
  On the engine's one forced initial decision, which is not a month-end, the
  current month is incomplete and is excluded.
* The target month is (month of t) % 12 + 1, so December targets January.
* lookback = 700 sessions (about 33 months), the maximum the rules allow.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "EWM"
LOOKBACK = 700


class Strategy(BaseStrategy):
    universe = ["EWM"]
    rebalance = "M"
    lookback = LOOKBACK

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        closes = prices[TICKER].dropna()
        month_end = closes.groupby(closes.index.to_period("M")).last()
        if not ctx.is_month_end:
            month_end = month_end.iloc[:-1]  # drop the incomplete current month
        monthly = month_end.pct_change().iloc[1:].dropna()

        target = ctx.date.month % 12 + 1
        same_month = monthly[monthly.index.month == target]
        if len(same_month) == 0:
            return {TICKER: 0.0}
        avg = float(same_month.mean())
        return {TICKER: 1.0 if avg > 0.0 else 0.0}
