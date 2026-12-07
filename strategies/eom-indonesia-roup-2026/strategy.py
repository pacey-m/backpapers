"""Indonesian end-of-month premium (last two trading days).

Paper: Roup, A. (2026), "The Turn of the Month Is at the End of the Month in
Jakarta: Calendar Premia in Southeast Asian Equity Markets, Their Anatomy and
Decay, 2000-2026", Zenodo. doi:10.5281/zenodo.24680410

Rules (meta.json "rules"):
1. The strategy is evaluated every NYSE session t. For each t, count r = the
   number of weekdays (Monday to Friday) strictly after t that fall in the same
   calendar month as t. Weekdays are used to approximate the remaining trading
   sessions of the month.
2. If r equals 3 or 2, the target weight is 100% in EIDO. Otherwise (r = 1,
   r = 0 or r > 3) the target weight is 0% and the capital stays in cash, which
   earns nothing.
3. Orders fill at the next session's close. The decision taken when r = 3
   therefore buys at the close of the third-to-last session of the month. The
   decision taken when r = 1 sells at the close of the last session. The
   position thus earns the returns of the last two trading sessions of each
   month.
4. The rule is long-only, uses no leverage and is fully invested (weight 1.0)
   during the window. The target is returned on every session, so repeated
   identical targets generate no trades.

Implementation notes
* r is computed from the calendar alone: the length of
  pd.date_range(t + 1 day, last calendar day of t's month, freq="B"). No holiday
  calendar is used, so ctx.sessions_left_in_month (the NYSE count) is
  deliberately not used; rule 1 specifies weekdays.
* The target is returned on every session (including the forced first
  decision); the engine does not trade when the target equals the holding.
* No history is needed beyond the decision date's price. If EIDO has no valid
  price on t, the target is 0.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "EIDO"
WINDOW_R = (2, 3)
WEIGHT_IN = 1.0


def weekdays_left_in_month(t: pd.Timestamp) -> int:
    """Weekdays strictly after t in t's calendar month."""
    day = t.normalize()
    month_last = day + pd.offsets.MonthEnd(0)
    start = day + pd.Timedelta(days=1)
    if start > month_last:
        return 0
    return len(pd.date_range(start, month_last, freq="B"))


class Strategy(BaseStrategy):
    universe = ["EIDO"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) == 0 or TICKER not in prices.columns:
            return {TICKER: 0.0}
        last = prices[TICKER].iloc[-1]
        if pd.isna(last) or not math.isfinite(float(last)) or float(last) <= 0.0:
            return {TICKER: 0.0}
        r = weekdays_left_in_month(pd.Timestamp(ctx.date))
        return {TICKER: WEIGHT_IN if r in WINDOW_R else 0.0}
